#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
import random
import time

class MockTracker(Node):

    def __init__(self):
        super().__init__('mock_tracker')
        self.pub = self.create_publisher(Float32MultiArray, '/tracking/data', 10)
        self.timer = self.create_timer(0.1, self.publish_mock_data)
        
        self.start_time = time.time()
        self.mode = "SEARCH" # Cycle: SEARCH -> FOLLOW -> SEARCH

        self.get_logger().info("MOCK TRACKER STARTED (Test Only)")

    def publish_mock_data(self):
        # Scenario: 
        # 0-5s: Confidence 0 (Search)
        # 5-15s: Good Target (Follow)
        # 15s+: Close Target
        
        elapsed = time.time() - self.start_time
        msg = Float32MultiArray()
        
        if elapsed < 15.0:
            # SEARCH MODE
            angle = 0.0
            dist = 0.0
            conf = 0.0
            info = "NO TARGET"
        elif elapsed < 25.0:
            # FOLLOW MODE - Far away
            angle = 0.1
            dist = 2.0
            conf = 0.9
            info = "TARGET DETECTED"
        else:
            # FOLLOW MODE - At goal
            angle = 0.0
            dist = 1.0
            conf = 1.0
            info = "TARGET LOCKED"

        msg.data = [float(angle), float(dist), float(conf)]
        self.pub.publish(msg)
        self.get_logger().info(f"Mock Output: {info} {msg.data}", throttle_duration_sec=1.0)

def main():
    rclpy.init()
    node = MockTracker()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
