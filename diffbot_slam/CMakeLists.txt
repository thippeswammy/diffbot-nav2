cmake_minimum_required(VERSION 3.8)
project(diffbot_slam)

find_package(ament_cmake REQUIRED)

install(DIRECTORY config launch rviz maps
  DESTINATION share/${PROJECT_NAME}
)
install(PROGRAMS scripts/prepare_slam_cloud.py scripts/drive_for_mapping.py scripts/save_map_verify.py scripts/save_octomap.sh scripts/save_point_cloud_map.sh
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
