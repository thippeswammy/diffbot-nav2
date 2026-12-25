"""Build the 3D map again from a recorded bag (no simulator needed)."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter


def generate_launch_description():
    share = get_package_share_directory('diffbot_slam')
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true',
                              description='true: follow /clock (simulator or bag); false: wall clock'),
        SetParameter(name='use_sim_time', value=LaunchConfiguration('use_sim_time')),
        DeclareLaunchArgument('bag_file', description='Full path to the recorded bag folder'),
        # --clock makes the player the one source of /clock. Only the data topics are played, so
        # the /clock that bags recorded earlier also contain cannot compete with it.
        ExecuteProcess(cmd=['ros2', 'bag', 'play', LaunchConfiguration('bag_file'), '--clock', '100',
                            '--topics', '/velodyne_points', '/diff_cont/odom', '/tf', '/tf_static',
                            '/robot_description', '/joint_states'], output='screen'),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(
            os.path.join(share, 'launch', 'lidar_slam.launch.py'))),
        Node(package='rviz2', executable='rviz2', output='screen',
             arguments=['-d', os.path.join(share, 'rviz', 'offline_mapping.rviz')]),
    ])
