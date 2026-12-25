import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node, SetParameter
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    xacro_file = os.path.join(
        get_package_share_directory('diffbot_description'), 'urdf', 'diffbot.urdf.xacro')
    robot_description = ParameterValue(
        Command(['xacro ', xacro_file, ' controllers_file:=', LaunchConfiguration('controllers_file')]),
        value_type=str)

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='false',
                              description='true: follow /clock (simulator or bag); false: wall clock'),
        SetParameter(name='use_sim_time', value=LaunchConfiguration('use_sim_time')),
        DeclareLaunchArgument('controllers_file', default_value='""'),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_description,
                         'use_sim_time': LaunchConfiguration('use_sim_time')}]),
    ])
