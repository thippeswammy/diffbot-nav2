"""Navigate in simulation using a previously saved point cloud map."""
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
    saved_map = os.path.join(get_package_share_directory('diffbot_slam'), 'maps', 'map.pcd')
    rviz_config = os.path.join(get_package_share_directory('diffbot_navigation'), 'rviz', 'navigation.rviz')
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true',
                              description='true: follow /clock (simulator or bag); false: wall clock'),
        SetParameter(name='use_sim_time', value=LaunchConfiguration('use_sim_time')),
        DeclareLaunchArgument('map_file', default_value=saved_map),
        DeclareLaunchArgument('gui', default_value='true', description='Show the Gazebo window'),
        DeclareLaunchArgument('rviz', default_value='true'),
        include('diffbot_gazebo', 'simulation.launch.py', {'gui': LaunchConfiguration('gui')}),
        # parameter names differ between Humble and Jazzy, so both are given
        Node(package='pcl_ros', executable='pcd_to_pointcloud', name='pcd_to_pointcloud', output='screen',
             parameters=[{'file_name': LaunchConfiguration('map_file'),
                          'tf_frame': 'map', 'frame_id': 'map', 'publishing_period_ms': 1000, 'interval': 1.0}],
             remappings=[('cloud_pcd', '/map_cloud')]),
        include('diffbot_slam', 'octomap.launch.py', {'cloud_topic': '/map_cloud'}),
        TimerAction(period=5.0, actions=[include('diffbot_slam', 'lidar_slam.launch.py')]),
        TimerAction(period=10.0, actions=[include('diffbot_navigation', 'navigation.launch.py')]),
        TimerAction(period=12.0, actions=[
            Node(package='rviz2', executable='rviz2', arguments=['-d', rviz_config], output='screen',
                 condition=IfCondition(LaunchConfiguration('rviz')))]),
    ])
