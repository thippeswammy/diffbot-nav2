cmake_minimum_required(VERSION 3.8)
project(diffbot_navigation)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(grid_map_ros REQUIRED)
find_package(grid_map_msgs REQUIRED)
find_package(grid_map_pcl REQUIRED)
find_package(pcl_conversions REQUIRED)

find_package(PCL REQUIRED COMPONENTS common io filters)

add_executable(traversability_loader src/traversability_loader.cpp)
ament_target_dependencies(traversability_loader
  rclcpp
  grid_map_ros
  grid_map_msgs
  grid_map_pcl
  pcl_conversions
)
target_include_directories(traversability_loader PRIVATE ${PCL_INCLUDE_DIRS})
target_link_libraries(traversability_loader ${PCL_LIBRARIES})
install(TARGETS traversability_loader
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY config launch rviz
  DESTINATION share/${PROJECT_NAME}
)
install(PROGRAMS scripts/send_goal.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
