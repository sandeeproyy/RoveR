#!/usr/bin/env python3
"""
display.launch.py - view the rover in RViz2 (no physics).

Runs robot_state_publisher, the joint_state_publisher_gui (sliders to move
the passive rocker/bogie joints by hand), and RViz2. Use this to sanity-check
the URDF before launching Gazebo.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg = get_package_share_directory('lunar_rover')
    xacro_file = os.path.join(pkg, 'urdf', 'rover.urdf.xacro')
    rviz_file = os.path.join(pkg, 'config', 'rover.rviz')

    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    return LaunchDescription([
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_description}],
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            output='screen',
            arguments=['-d', rviz_file],
        ),
    ])
