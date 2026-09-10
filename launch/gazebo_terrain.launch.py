#!/usr/bin/env python3
"""
gazebo_terrain.launch.py - spawn the rover on the generated heightmap terrain.

Prereq (run once, then rebuild so the PNGs are installed):
    python3 scripts/make_heightmap.py
    colcon build --packages-select lunar_rover && source install/setup.bash

This adds the installed worlds/ dir to GAZEBO_RESOURCE_PATH so the
`file://media/...` URIs in lunar_terrain.world resolve, and spawns the rover a
little above the flattened central pad so it settles onto level ground.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import AppendEnvironmentVariable, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg = get_package_share_directory('lunar_rover')
    gazebo_ros = get_package_share_directory('gazebo_ros')

    xacro_file = os.path.join(pkg, 'urdf', 'rover.urdf.xacro')
    world_file = os.path.join(pkg, 'worlds', 'lunar_terrain.world')
    worlds_dir = os.path.join(pkg, 'worlds')

    # Let Gazebo find worlds/media/*.png referenced as file://media/...
    resource_path = AppendEnvironmentVariable('GAZEBO_RESOURCE_PATH', worlds_dir)

    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
    )

    gzserver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros, 'launch', 'gzserver.launch.py')),
        launch_arguments={'world': world_file, 'verbose': 'true'}.items(),
    )
    gzclient = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros, 'launch', 'gzclient.launch.py')),
    )

    # Central pad sits low (~0.3 m); spawn above it and let it settle.
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        output='screen',
        arguments=['-topic', 'robot_description', '-entity', 'lunar_rover', '-z', '1.0'],
    )

    return LaunchDescription([
        resource_path,
        robot_state_publisher,
        gzserver,
        gzclient,
        spawn_entity,
    ])
