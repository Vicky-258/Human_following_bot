#!/usr/bin/env python3

import math
import time
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool, Float32


class LidarSafetyNode(Node):

    def __init__(self):
        super().__init__('lidar_safety_node')

        # ===== SAFETY PARAMETERS =====
        self.FRONT_ANGLE = math.radians(30)   # ±30°
        self.OBSTACLE_DIST = 0.6              # meters
        self.STOP_DIST = 0.25                 # meters (DO NOT CHANGE)
        self.MIN_WIDTH_POINTS = 8             # NEW: robustness
        self.RAPID_DROP = 0.3                 # meters
        self.TIME_WINDOW = 0.2                # seconds

        # ===== INTERNAL STATE =====
        self.prev_min_dist = None
        self.prev_time = None
        self.stop_latched = False

        # ===== SUBSCRIBE TO LIDAR =====
        self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )

        # ===== PUBLISH SAFETY FLAGS =====
        self.pub_obstacle = self.create_publisher(
            Bool, '/safety/obstacle_flag', 10
        )

        self.pub_stop = self.create_publisher(
            Bool, '/safety/stop_gesture', 10
        )

        self.pub_min_dist = self.create_publisher(
            Float32, '/safety/min_front_dist', 10
        )

        self.get_logger().info("LIDAR SAFETY NODE ACTIVE (ROBUST MODE)")

    # =====================================================

    def scan_callback(self, scan: LaserScan):
        now = time.time()

        front_distances = []

        # ===== FILTER + FRONT SECTOR =====
        for i, dist in enumerate(scan.ranges):
            angle = scan.angle_min + i * scan.angle_increment

            if abs(angle) > self.FRONT_ANGLE:
                continue

            if dist == 0.0 or math.isinf(dist) or math.isnan(dist):
                continue

            front_distances.append(dist)

        # ===== FAIL-SAFE =====
        if not front_distances:
            min_front_dist = 0.0
            obstacle_flag = True
        else:
            min_front_dist = min(front_distances)

            # ===== ROBUST WIDTH-BASED OBSTACLE DETECTION =====
            max_consecutive = 0
            current_consecutive = 0

            for dist in front_distances:
                if dist < self.OBSTACLE_DIST:
                    current_consecutive += 1
                    max_consecutive = max(max_consecutive, current_consecutive)
                else:
                    current_consecutive = 0

            obstacle_flag = max_consecutive >= self.MIN_WIDTH_POINTS

        # ===== STOP GESTURE (STRICT, UNCHANGED) =====
        if min_front_dist < self.STOP_DIST:
            self.stop_latched = True

        if self.prev_min_dist is not None:
            delta_d = self.prev_min_dist - min_front_dist
            delta_t = now - self.prev_time

            if delta_t < self.TIME_WINDOW and delta_d > self.RAPID_DROP:
                self.stop_latched = True

        self.prev_min_dist = min_front_dist
        self.prev_time = now

        # ===== PUBLISH OUTPUTS =====
        self.pub_obstacle.publish(Bool(data=obstacle_flag))
        self.pub_stop.publish(Bool(data=self.stop_latched))
        self.pub_min_dist.publish(Float32(data=min_front_dist))

        # ===== LOG =====
        self.get_logger().info(
            f"min_front={min_front_dist:.2f} | "
            f"obstacle={obstacle_flag} | STOP={self.stop_latched}"
        )


def main(args=None):
    rclpy.init(args=args)
    node = LidarSafetyNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

