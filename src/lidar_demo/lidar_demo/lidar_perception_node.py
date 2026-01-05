#!/usr/bin/env python3

import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import String

# ==============================================================================
# DISCLAIMER:
# This node is for VISUALIZATION AND EXPERIMENTAL PURPOSES ONLY.
# It MUST NOT be used for safety-critical decisions or navigation control.
# Safety authority resides solely in `lidar_safety_node`.
# ==============================================================================


class LidarPerceptionNode(Node):

    def __init__(self):
        super().__init__('lidar_perception_node')

        # ===== PARAMETERS =====
        self.FRONT_ANGLE = math.radians(60)
        self.CLUSTER_DIST = 0.15
        self.MIN_POINTS = 5
        self.MATCH_DIST = 0.3          # max distance change to match object
        self.MAX_MISSES = 3            # frames before object disappears

        # ===== STATE =====
        self.next_id = 0
        self.tracked_objects = {}  # id -> object data

        # ===== SUB =====
        self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )

        # ===== PUB =====
        self.pub_objects = self.create_publisher(
            String,
            '/perception/tracked_objects',
            10
        )

        self.get_logger().info("LIDAR PERCEPTION NODE (TRACKING ENABLED)")

    # =====================================================

    def scan_callback(self, scan: LaserScan):

        points = []

        for i, dist in enumerate(scan.ranges):
            angle = scan.angle_min + i * scan.angle_increment

            if abs(angle) > self.FRONT_ANGLE:
                continue
            if dist == 0.0 or math.isinf(dist) or math.isnan(dist):
                continue

            points.append((dist, angle))

        # -------- CLUSTER --------
        clusters = []
        current = []

        for p in points:
            if not current:
                current.append(p)
            else:
                if abs(p[0] - current[-1][0]) < self.CLUSTER_DIST:
                    current.append(p)
                else:
                    clusters.append(current)
                    current = [p]

        if current:
            clusters.append(current)

        # -------- BUILD OBJECTS --------
        detected = []

        for c in clusters:
            if len(c) >= self.MIN_POINTS:
                dists = [p[0] for p in c]
                angles = [p[1] for p in c]
                detected.append({
                    'distance': min(dists),
                    'angle': sum(angles) / len(angles),
                    'width': len(c)
                })

        # -------- TRACKING --------
        updated = {}

        for obj in detected:
            matched_id = None

            for oid, prev in self.tracked_objects.items():
                if abs(prev['distance'] - obj['distance']) < self.MATCH_DIST:
                    matched_id = oid
                    break

            if matched_id is not None:
                prev = self.tracked_objects[matched_id]
                prev.update(obj)
                prev['age'] += 1
                prev['miss'] = 0
                updated[matched_id] = prev
            else:
                updated[self.next_id] = {
                    'id': self.next_id,
                    'distance': obj['distance'],
                    'angle': obj['angle'],
                    'width': obj['width'],
                    'age': 1,
                    'miss': 0
                }
                self.next_id += 1

        # -------- HANDLE MISSES --------
        for oid, prev in self.tracked_objects.items():
            if oid not in updated:
                prev['miss'] += 1
                if prev['miss'] <= self.MAX_MISSES:
                    updated[oid] = prev

        self.tracked_objects = updated

        # -------- PUBLISH --------
        msg = "Tracked objects: " + str(list(self.tracked_objects.values()))
        self.pub_objects.publish(String(data=msg))
        self.get_logger().info(msg)


def main(args=None):
    rclpy.init(args=args)
    node = LidarPerceptionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

