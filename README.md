# diffbot-nav2

`diffbot` is a simulated robot with two driven wheels, two casters, a 16-beam 3D lidar, a camera and a depth camera. It maps with 3D lidar SLAM (`lidarslam_ros2`) and navigates with **Nav2** on a flat occupancy grid, so it is meant for level floors.

## Packages

Each folder has one job.

| Folder | What it holds |
|---|---|
| `diffbot_description` | The robot model: chassis, sensors, ros2_control |
| `diffbot_gazebo` | Simulation: worlds, controllers, Gazebo-to-ROS bridge |
| `diffbot_slam` | 3D lidar SLAM, OctoMap, data recording, saved maps |
| `diffbot_navigation` | Nav2 settings and launch, traversability maps |
| `diffbot_bringup` | Starts everything at once, keyboard teleop |
| `external` | Third-party code (`lidarslam_ros2`, a git submodule) |

## Requirements

- **ROS 2 Jazzy** with the new Gazebo (Harmonic). This is the tested setup.
- **ROS 2 Humble** with Gazebo Fortress: the launch files and settings allow for it, but **it has not been built or run**.

## Build

```bash
mkdir -p diffbot-nav2-ws/src && cd diffbot-nav2-ws/src
git clone --recursive https://github.com/thippeswammy/diffbot-nav2
cd ..
rosdep install --from-paths src --ignore-src -r -y
colcon build
source install/setup.bash
```

## Run

```bash
ros2 launch diffbot_bringup sim_slam_nav.launch.py
```

This starts Gazebo with `obstacles.world`, then SLAM, OctoMap, Nav2 and RViz. Give a goal with RViz's **Nav2 Goal** tool, or:

```bash
ros2 run diffbot_navigation send_goal.py 3.0 2.0
```

Options: `world:=<file>`, `gui:=false`, `rviz:=false`.

### Other things you can start

| Command | What it does |
|---|---|
| `ros2 launch diffbot_gazebo simulation.launch.py` | Simulation only |
| `ros2 run diffbot_bringup keyboard_teleop.py` | Drive with the keyboard |
| `ros2 run diffbot_slam drive_for_mapping.py` | Drive around at random |
| `ros2 run diffbot_slam save_point_cloud_map.sh` | Save the SLAM map as `map.pcd` |
| `ros2 run diffbot_slam save_octomap.sh my_map.bt` | Save the OctoMap |
| `ros2 launch diffbot_slam record_data.launch.py` | Simulate and record a bag |
| `ros2 launch diffbot_slam offline_mapping.launch.py bag_file:=<folder>` | Map again from a bag |
| `ros2 launch diffbot_slam view_map.launch.py map_file:=<file.pcd>` | Look at a saved map |
| `ros2 launch diffbot_navigation navigate_saved_map.launch.py map_file:=<file.pcd>` | Simulate and navigate with a saved map |
| `ros2 launch diffbot_navigation traversability.launch.py pcd_filename:=<file.pcd>` | Publish `/traversability_map` |

To let Nav2 use the traversability map, start `traversability.launch.py` and add `traversability:=true` to `navigation.launch.py`.

## Clock

Every launch file takes `use_sim_time` and applies it to all the nodes it starts.

| Launch files | Default | Time comes from |
|---|---|---|
| All others | `true` | `/clock`, from Gazebo or from a bag being played |
| `view_map.launch.py`, `state_publisher.launch.py` | `false` | the computer's clock |

- `record_data.launch.py` stamps the bag with simulator time and does not record `/clock`.
- `offline_mapping.launch.py` plays the bag with `--clock`, so the player is the only source of `/clock`. To play a bag yourself, use `ros2 bag play <folder> --clock`. If the bag already contains `/clock`, leave that topic out with `--topics`.
- `send_goal.py` and `drive_for_mapping.py` use simulator time unless you pass `use_sim_time` yourself.

## How the parts connect

```
Gazebo ── /velodyne_points ──┬─> prepare_slam_cloud ─> lidarslam ─> /map_cloud, map -> odom
                             ├─> octomap_server ─> /projected_map ─> Nav2 global costmap
                             └─> Nav2 costmaps
Nav2 ─> /cmd_vel ─> twist_mux ─> diff_cont ─> wheels, odom -> base_link
```

`prepare_slam_cloud` removes the floor from each scan and holds the scan until the wheel odometry for it has arrived. Without that wait, `lidarslam` treats late odometry as zero and its pose jumps.

## Known limits

- The bridge that carries `/clock` can abort with `failed to publish message`, mostly while nodes are starting. It restarts by itself; an error line in the log is expected.
- The saved map in `diffbot_slam/maps` was made with the earlier Gazebo Classic setup and does not match the current worlds exactly.
- The wheel odometry drifts if the robot pushes against an obstacle; SLAM corrects it.
- There is no driver for a real robot here: the hardware interface is the simulator's.

## Related repositories

- [skidbot-mesh-nav](https://github.com/thippeswammy/skidbot-mesh-nav): a different, four-wheel robot that navigates on a 3D surface mesh, for uneven ground.
- The 2D lidar stack was removed from this repository. Its last state here is tagged [`archive/2d-navigation`](https://github.com/thippeswammy/diffbot-nav2/tree/archive/2d-navigation).
- The layout before this restructure is tagged [`before-restructure`](https://github.com/thippeswammy/diffbot-nav2/tree/before-restructure).
