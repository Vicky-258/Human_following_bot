#!/usr/bin/env python3


import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, Float32, String


class SupervisorNode(Node):

    def __init__(self):
        super().__init__('supervisor_node')

        # ==============================================================================
        # NOTE: This node is for LEGACY / MONITORING purposes only.
        # It visualizes the safety state but DOES NOT control the motors.
        # The Actuation Authority is `fusion_tracking/decision_node.py` (Member 4).
        # ==============================================================================

        # ===== PARAMETERS =====
        self.BASE_STOP_DIST = 0.25
        self.SPEED_FACTOR = 0.5          # dynamic scaling

        # ===== STATE =====
        self.current_speed = 0.0
        self.stop_active = False
        # self.last_obstacle_time = time.time() # Removed: No implicit unlatching

        # ===== SUBSCRIPTIONS =====
        self.create_subscription(Bool, '/safety/stop_gesture', self.stop_cb, 10)
        self.create_subscription(Bool, '/safety/obstacle_flag', self.obs_cb, 10)
        self.create_subscription(Float32, '/safety/min_front_dist', self.dist_cb, 10)

        # ===== PUBLISHERS =====
        self.pub_state = self.create_publisher(String, '/supervisor/state', 10)
        self.pub_allow = self.create_publisher(Bool, '/supervisor/allow_motion', 10)

        self.get_logger().info("SUPERVISOR NODE ACTIVE")

    # =====================================================

    def stop_cb(self, msg):
        if msg.data:
            self.stop_active = True

    def obs_cb(self, msg):
        if msg.data:
            # Note: We just track that an obstacle exists, but unlatching is not time-based anymore.
            pass

    def dist_cb(self, msg):
        # Dummy speed logic for now (future: real odom)
        self.current_speed = min(1.0, msg.data)

        self.evaluate_state()

    # =====================================================

    def evaluate_state(self):
        # Supervisor strictly obeys the safety latch
        # No unlatching logic here - safety node is the authority.
        
        # Use ROS time for consistency (though less critical here without time-based unlatching)
        # now = self.get_clock().now() 

        if self.stop_active:
            state = "STOP"
            allow = False
        else:
            state = "MOVE"
            allow = True

        # ----- PUBLISH -----
        self.pub_state.publish(String(data=state))
        self.pub_allow.publish(Bool(data=allow))

        # Throttle to prevent spam
        self.get_logger().info(
            f"STATE={state} | allow={allow} | speed={self.current_speed:.2f}",
            throttle_duration_sec=1.0
        )


def main(args=None):
    rclpy.init(args=args)
    node = SupervisorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
