"""Show a saved point cloud map in RViz."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter


def generate_launch_description():
    share = get_package_share_directory('diffbot_slam')
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='false',
                              description='true: follow /clock (simulator or bag); false: wall clock'),
        SetParameter(name='use_sim_time', value=LaunchConfiguration('use_sim_time')),
        DeclareLaunchArgument('map_file', default_value=os.path.join(share, 'maps', 'map.pcd')),
        DeclareLaunchArgument('rviz', default_value='true'),
        # parameter names differ between Humble and Jazzy, so both are given
        Node(package='pcl_ros', executable='pcd_to_pointcloud', name='pcd_to_pointcloud', output='screen',
             parameters=[{'file_name': LaunchConfiguration('map_file'), 'tf_frame': 'map', 'frame_id': 'map',
                          'publishing_period_ms': 1000, 'interval': 1.0}],
             remappings=[('cloud_pcd', '/map_cloud')]),
        Node(package='rviz2', executable='rviz2', output='screen',
             arguments=['-d', os.path.join(share, 'rviz', 'offline_mapping.rviz')],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
