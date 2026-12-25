"""Run the simulation and record a bag for offline mapping. Drive the robot while it records."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription, OpaqueFunction, TimerAction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter

TOPICS = ['/velodyne_points', '/diff_cont/odom', '/tf', '/tf_static', '/robot_description',
          '/joint_states']


def record(context):
    command = ['ros2', 'bag', 'record', '-o', LaunchConfiguration('bag').perform(context)]
    if LaunchConfiguration('use_sim_time').perform(context).lower() == 'true':
        command.append('--use-sim-time')   # stamp the bag with the same clock as the data in it
    return [ExecuteProcess(cmd=[*command, *TOPICS], output='screen')]


def generate_launch_description():
    gazebo = get_package_share_directory('diffbot_gazebo')
    rviz_config = os.path.join(get_package_share_directory('diffbot_slam'), 'rviz', 'record_data.rviz')
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true',
                              description='true: follow /clock (simulator or bag); false: wall clock'),
        SetParameter(name='use_sim_time', value=LaunchConfiguration('use_sim_time')),
        DeclareLaunchArgument('world', default_value=os.path.join(gazebo, 'worlds', 'obstacles.world')),
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('bag', default_value='diffbot_mapping_bag', description='Output folder'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gazebo, 'launch', 'simulation.launch.py')),
            launch_arguments={'world': LaunchConfiguration('world'),
                              'gui': LaunchConfiguration('gui')}.items()),
        Node(package='rviz2', executable='rviz2', arguments=['-d', rviz_config], output='screen',
             condition=IfCondition(LaunchConfiguration('rviz'))),
        TimerAction(period=10.0, actions=[OpaqueFunction(function=record)]),
    ])
