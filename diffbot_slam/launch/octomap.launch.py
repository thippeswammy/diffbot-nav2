"""OctoMap from the lidar; its flat projection (/projected_map) is Nav2's global map."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetParameter


def octomap(context):
    parameters = {
        'resolution': 0.05,
        'frame_id': 'map',
        'base_frame_id': 'base_link',
        'sensor_model.max_range': 10.0,
        # map height 0 is the wheel axle, so this leaves the floor out of the 2D map
        'occupancy_min_z': 0.0,
        'occupancy_max_z': 1.0,
    }
    map_path = LaunchConfiguration('map_path').perform(context)
    if map_path:
        parameters['octomap_path'] = map_path
    return [Node(package='octomap_server', executable='octomap_server_node', name='octomap_server',
                 output='screen', parameters=[parameters],
                 remappings=[('cloud_in', LaunchConfiguration('cloud_topic'))])]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true',
                              description='true: follow /clock (simulator or bag); false: wall clock'),
        SetParameter(name='use_sim_time', value=LaunchConfiguration('use_sim_time')),
        DeclareLaunchArgument('cloud_topic', default_value='/velodyne_points'),
        DeclareLaunchArgument('map_path', default_value='', description='.bt map to load'),
        OpaqueFunction(function=octomap),
    ])
