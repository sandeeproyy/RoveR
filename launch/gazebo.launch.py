#!/usr/bin/env python3
"""
gazebo.launch.py - spawn the rover in Gazebo Classic under lunar gravity.

Pipeline:
  1. robot_state_publisher  (publishes /robot_description + TF, sim time on)
  2. gzserver + gzclient    (loads worlds/lunar.world, gravity = 1.62 m/s^2)
  3. spawn_entity.py        (spawns the rover from /robot_description)

Drive it afterwards with:
  ros2 run teleop_twist_keyboard teleop_twist_keyboard
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg = get_package_share_directory('lunar_rover')
    gazebo_ros = get_package_share_directory('gazebo_ros')

    xacro_file = os.path.join(pkg, 'urdf', 'rover.urdf.xacro')
    world_file = os.path.join(pkg, 'worlds', 'lunar.world')

    world_arg = DeclareLaunchArgument('world', default_value=world_file,
                                      description='Gazebo world file')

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
        launch_arguments={'world': LaunchConfiguration('world'),
                          'verbose': 'true'}.items(),
    )

    gzclient = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros, 'launch', 'gzclient.launch.py')),
    )

    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        output='screen',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'lunar_rover',
            # Wheel bottoms are at z=-0.41 in base_link, so 0.42 is a 1 cm drop:
            # enough to avoid initial ground interpenetration, small enough that
            # the suspension barely notices.
            '-z', '0.42',
        ],
    )

    return LaunchDescription([
        world_arg,
        robot_state_publisher,
        gzserver,
        gzclient,
        spawn_entity,
    ])
