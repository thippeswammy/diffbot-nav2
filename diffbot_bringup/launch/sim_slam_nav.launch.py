"""Everything in one go: simulation, 3D lidar SLAM, OctoMap, Nav2 and RViz."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter


def include(package, name, arguments=None):
    path = os.path.join(get_package_share_directory(package), 'launch', name)
    return IncludeLaunchDescription(PythonLaunchDescriptionSource(path),
                                    launch_arguments=(arguments or {}).items())


def generate_launch_description():
    world = os.path.join(get_package_share_directory('diffbot_gazebo'), 'worlds', 'obstacles.world')
    rviz_config = os.path.join(get_package_share_directory('diffbot_navigation'), 'rviz', 'navigation.rviz')
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true',
                              description='true: follow /clock (simulator or bag); false: wall clock'),
        SetParameter(name='use_sim_time', value=LaunchConfiguration('use_sim_time')),
        DeclareLaunchArgument('world', default_value=world),
        DeclareLaunchArgument('gui', default_value='true', description='Show the Gazebo window'),
        DeclareLaunchArgument('rviz', default_value='true'),
        include('diffbot_gazebo', 'simulation.launch.py',
                {'world': LaunchConfiguration('world'), 'gui': LaunchConfiguration('gui')}),
        # leave time for the simulator and wheel controller, which provides odom
        TimerAction(period=15.0, actions=[
            include('diffbot_slam', 'lidar_slam.launch.py'),
            include('diffbot_slam', 'octomap.launch.py'),
            include('diffbot_navigation', 'navigation.launch.py'),
            Node(package='rviz2', executable='rviz2', arguments=['-d', rviz_config], output='screen', condition=IfCondition(LaunchConfiguration('rviz'))),
        ]),
    ])
