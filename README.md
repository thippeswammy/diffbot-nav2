# nav2-3d-lidar-robot

A differential-drive robot with a 3D lidar (VLP-16) and an IMU, using **Nav2** for navigation and `lidarslam_ros2` for 3D SLAM.

| Package | Contents |
|---|---|
| `lidar3d_bot` | Robot model (Xacro), worlds, ros2_control and simulation launch |
| `lidar3d_bot_nav2` | 3D lidar SLAM, Nav2 parameters and navigation launch |
| `lidarslam_ros2` | Third-party SLAM, as a git submodule |

## Requirements

**ROS 2 Humble with Gazebo Classic** for simulation.

On ROS 2 Jazzy the packages build, but the simulation does not run: Jazzy has no Gazebo Classic. Running it there means porting the model and launch files to the new Gazebo.

## Build

```bash
mkdir -p ws/src && cd ws/src
git clone --recursive https://github.com/thippeswammy/nav2-3d-lidar-robot
cd ..
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

## Run

```bash
ros2 launch lidar3d_bot_nav2 nav_3d_lidar.launch.py
```

This starts the simulation on `ramps.world`, then SLAM and Nav2. Send a goal with RViz's **Nav2 Goal** tool.

## Related repositories

- Mesh-based navigation: [mesh-navigation-robot](https://github.com/thippeswammy/mesh-navigation-robot)
- The 2D lidar stack was removed from this repository. Its last state here is tagged [`archive/2d-navigation`](https://github.com/thippeswammy/nav2-3d-lidar-robot/tree/archive/2d-navigation).
