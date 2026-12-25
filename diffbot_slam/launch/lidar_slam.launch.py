"""3D lidar SLAM (lidarslam_ros2): builds /map_cloud and publishes map -> odom."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter


def generate_launch_description():
    config = os.path.join(get_package_share_directory('diffbot_slam'), 'config', 'lidar_slam.yaml')
    parameters = [LaunchConfiguration('main_param_dir'),
                  {'use_sim_time': LaunchConfiguration('use_sim_time')}]
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true',
                              description='true: follow /clock (simulator or bag); false: wall clock'),
        SetParameter(name='use_sim_time', value=LaunchConfiguration('use_sim_time')),
        DeclareLaunchArgument('main_param_dir', default_value=config),
        Node(package='diffbot_slam', executable='prepare_slam_cloud.py', output='screen',
             parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}],
             remappings=[('input', '/velodyne_points'), ('output', '/velodyne_points_slam')]),
        Node(package='scanmatcher', executable='scanmatcher_node', output='screen', parameters=parameters,
             remappings=[('/input_cloud', '/velodyne_points_slam'), ('/map', '/map_cloud'),
                         ('/odom', '/diff_cont/odom')]),
        Node(package='graph_based_slam', executable='graph_based_slam_node', output='screen',
             parameters=parameters),
    ])
