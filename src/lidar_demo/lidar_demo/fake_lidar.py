#!/usr/bin/env python3

import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


class FakeLidarNode(Node):

    def __init__(self):
        super().__init__('fake_lidar_node')

        self.publisher = self.create_publisher(LaserScan, '/scan', 10)
        self.timer = self.create_timer(0.1, self.publish_scan)

        self.get_logger().info("Fake LiDAR node started")

    def publish_scan(self):
        scan = LaserScan()
        scan.header.frame_id = "laser"
        scan.header.stamp = self.get_clock().now().to_msg()
        scan.angle_min = -math.pi
        scan.angle_max = math.pi
        scan.angle_increment = math.pi / 180
        scan.range_min = 0.05
        scan.range_max = 10.0

        # Default safe distances
        scan.ranges = [1.5] * 360


        self.publisher.publish(scan)
        self.get_logger().info("Publishing fake LiDAR scan")


def main(args=None):
    rclpy.init(args=args)
    node = FakeLidarNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
