"""The Nav2 servers. Listed here so the same set starts on Humble and Jazzy."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter

SERVERS = [  # package, executable, remappings
    ('nav2_controller', 'controller_server', [('cmd_vel', 'cmd_vel_nav')]),
    ('nav2_smoother', 'smoother_server', []),
    ('nav2_planner', 'planner_server', []),
    ('nav2_behaviors', 'behavior_server', [('cmd_vel', 'cmd_vel_nav')]),
    ('nav2_bt_navigator', 'bt_navigator', []),
    ('nav2_waypoint_follower', 'waypoint_follower', []),
    ('nav2_velocity_smoother', 'velocity_smoother',
     [('cmd_vel', 'cmd_vel_nav'), ('cmd_vel_smoothed', 'cmd_vel')]),
]


def servers(context):
    config = os.path.join(get_package_share_directory('diffbot_navigation'), 'config')
    params = [os.path.join(config, 'nav2.yaml')]
    if os.environ.get('ROS_DISTRO') == 'humble':
        params.append(os.path.join(config, 'nav2_humble.yaml'))
    if LaunchConfiguration('traversability').perform(context).lower() == 'true':
        params.append(os.path.join(config, 'traversability_layer.yaml'))

    nodes = [Node(package=package, executable=name, name=name, output='screen',
                  parameters=params, remappings=remappings)
             for package, name, remappings in SERVERS]
    nodes.append(Node(
        package='nav2_lifecycle_manager', executable='lifecycle_manager', name='lifecycle_manager_navigation',
        output='screen',
        parameters=[{'autostart': True,
                     'node_names': [name for _, name, _ in SERVERS]}]))
    return nodes


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true',
                              description='true: follow /clock (simulator or bag); false: wall clock'),
        SetParameter(name='use_sim_time', value=LaunchConfiguration('use_sim_time')),
        DeclareLaunchArgument('traversability', default_value='false',
                              description='Also use /traversability_map'),
        OpaqueFunction(function=servers),
    ])
