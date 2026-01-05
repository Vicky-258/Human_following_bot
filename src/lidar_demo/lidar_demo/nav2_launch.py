from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='nav2_bringup',
            executable='navigation_launch.py',
            name='nav2',
            output='screen',
            parameters=['nav2_params.yaml']
        )
    ])
