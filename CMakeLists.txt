cmake_minimum_required(VERSION 3.8)
project(lunar_rover)

find_package(ament_cmake REQUIRED)

# This is a description/simulation-only package: no compiled nodes.
# Just install the resource folders so ROS 2 tooling can find them.
install(DIRECTORY
  urdf
  launch
  config
  worlds
  scripts
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
