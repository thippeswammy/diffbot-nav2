"""diffbot in Gazebo: world, robot, controllers, topic bridge and velocity mux."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument, IncludeLaunchDescription,
                            OpaqueFunction, RegisterEventHandler)
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node, SetParameter

HUMBLE = os.environ.get('ROS_DISTRO') == 'humble'


def gazebo(context):
    args = '-r ' + LaunchConfiguration('world').perform(context)
    if LaunchConfiguration('gui').perform(context).lower() != 'true':
        args += ' -s'
    return [IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': args}.items())]


def generate_launch_description():
    share = get_package_share_directory('diffbot_gazebo')
    controllers = os.path.join(share, 'config', 'controllers.yaml')

    state_publisher = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(
            get_package_share_directory('diffbot_description'), 'launch', 'state_publisher.launch.py')),
        launch_arguments={'use_sim_time': 'true', 'controllers_file': controllers}.items())

    spawn = Node(package='ros_gz_sim', executable='create', output='screen',
                 arguments=['-name', 'diffbot', '-topic', 'robot_description', '-z', LaunchConfiguration('z')])

    spawners = [Node(package='controller_manager', executable='spawner', arguments=[name])
                for name in ('joint_broad', 'diff_cont')]

    mux_output = '/diff_cont/cmd_vel_unstamped' if HUMBLE else '/cmd_vel_mux'
    actions = [
        DeclareLaunchArgument('use_sim_time', default_value='true',
                              description='true: follow /clock (simulator or bag); false: wall clock'),
        SetParameter(name='use_sim_time', value=LaunchConfiguration('use_sim_time')),
        DeclareLaunchArgument('world', default_value=os.path.join(share, 'worlds', 'obstacles.world')),
        # the middle of the rough terrain is a 2 m hill
        DeclareLaunchArgument('z', description='Height the robot is dropped from', default_value=PythonExpression(
            ["2.3 if 'rough_terrain' in '", LaunchConfiguration('world'), "' else 0.3"])),
        DeclareLaunchArgument('gui', default_value='true', description='Show the Gazebo window'),
        # lets worlds refer to their own files as model://diffbot_gazebo/...
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.dirname(share)),
        AppendEnvironmentVariable('IGN_GAZEBO_RESOURCE_PATH', os.path.dirname(share)),
        OpaqueFunction(function=gazebo),
        state_publisher,
        spawn,
        RegisterEventHandler(OnProcessExit(target_action=spawn, on_exit=spawners)),
        # The clock has a bridge of its own: publishing /clock now and then fails while nodes are
        # starting, which aborts the bridge. It is restarted, and the sensors are not interrupted.
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='clock_bridge', output='screen',
             respawn=True, respawn_delay=0.2,
             arguments=['/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock']),
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='sensor_bridge', output='screen',
             respawn=True, respawn_delay=1.0,
             parameters=[{'config_file': os.path.join(share, 'config', 'bridge.yaml'),
                          'use_sim_time': True}]),
        Node(package='twist_mux', executable='twist_mux', output='screen',
             parameters=[os.path.join(share, 'config', 'twist_mux.yaml')],
             remappings=[('cmd_vel_out', mux_output)]),
    ]
    if not HUMBLE:
        actions.append(Node(package='diffbot_gazebo', executable='stamp_cmd_vel.py'))
    return LaunchDescription(actions)
