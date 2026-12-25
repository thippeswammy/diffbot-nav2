"""Turn a saved point cloud map into /traversability_map (slope and roughness)."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter


def generate_launch_description():
    saved_map = os.path.join(get_package_share_directory('diffbot_slam'), 'maps', 'map.pcd')
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true',
                              description='true: follow /clock (simulator or bag); false: wall clock'),
        SetParameter(name='use_sim_time', value=LaunchConfiguration('use_sim_time')),
        DeclareLaunchArgument('pcd_filename', default_value=saved_map),
        Node(
            package='diffbot_navigation', executable='traversability_loader',
            name='traversability_loader', output='screen',
            parameters=[{
                'pcd_filename': LaunchConfiguration('pcd_filename'),
                'resolution': 0.05,
                'map_frame_id': 'map',
                'slope_threshold': 0.15,
                'roughness_threshold': 0.05,
            }]),
    ])
