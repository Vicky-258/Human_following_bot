#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, Float32MultiArray, String
from geometry_msgs.msg import Twist

class DecisionNode(Node):

    def __init__(self):
        super().__init__('decision_node')

        # ===== PARAMETERS =====
        self.MAX_LINEAR_SPEED = 0.5   # m/s
        self.MAX_ANGULAR_SPEED = 1.0  # rad/s
        self.TARGET_DISTANCE = 1.0    # meters (stop following at this distance)
        self.KP_LINEAR = 0.5
        self.KP_ANGULAR = 1.0

        # ===== STATE =====
        self.safety_stop = False      # From Member 2 (Latch logic handled there)
        self.last_target_data = None  # (angle, distance, confidence)
        self.current_state = "IDLE"

        # ===== SUBSCRIPTIONS =====
        # Safety (Member 2) - ABSOLUTE PRIORITY
        self.create_subscription(Bool, '/safety/stop_gesture', self.stop_cb, 10)
        self.create_subscription(Bool, '/safety/obstacle_flag', self.obstacle_cb, 10)

        # Tracking (Member 3)
        from geometry_msgs.msg import Point
        self.create_subscription(Point, '/target', self.tracking_cb, 10)

        # ===== PUBLISHERS =====
        self.pub_cmd_vel = self.create_publisher(Twist, '/cmd_vel', 10)
        self.pub_state = self.create_publisher(String, '/decision/state', 10)

        # Control Loop
        self.timer = self.create_timer(0.1, self.control_loop)

        self.get_logger().info("MEMBER 4 DECISION NODE ACTIVE")

    # =====================================================
    # CALLBACKS
    # =====================================================

    def stop_cb(self, msg):
        if msg.data:
            self.safety_stop = True
            self.get_logger().warn("SAFETY STOP TRIGGERED")

    def obstacle_cb(self, msg):
        if msg.data:
            self.safety_stop = True
            self.get_logger().warn("OBSTACLE STOP TRIGGERED")
        # Note: If false, we don't automatically clear safety_stop if it was latched by stop_gesture
        # But obstacle_flag might be transient. The requirement says:
        # "If either signal is TRUE... output zero velocities"

    def tracking_cb(self, msg):
        # Format from Member 3: x=angle, y=distance, z=confidence
        angle = msg.x
        distance = msg.y
        confidence = msg.z
        self.last_target_data = [angle, distance, confidence]

    # =====================================================
    # CONTROL LOOP (STATE MACHINE)
    # =====================================================

    def control_loop(self):
        # 1. READ LATEST INPUTS
        # Re-check safety flags from subscriptions (handled in CBs)
        # Note: We rely on the callbacks to set self.safety_stop if ANY safety signal is active.
        # However, for robustness, we should know if they are CURRENTLY true.
        # Since we use simple variables, we need to be careful about state clearing.
        # But wait - obstacle_flag is real-time. stop_gesture is latched by Member 2.
        # So if Member 2 says safe, we are safe.
        # Let's trust Member 2's specific topics.
        # Actually, for the loop, we should check if we received a STOP signal recently?
        # No, ROS topics are the source of truth.
        # Let's Refine: The stop_cb and obstacle_cb set the state.
        # The issue is "clearing" the state.
        # Member 2 is the authority. If Member 2 stops publishing True, are we clear?
        # Member 2 says: "Removing obstacle clears flag" (with delay).
        # So we should track the *current* values.
        
        # NOTE: A better pattern for safety is to clear the flag at start of loop and let callbacks ensure it?
        # No, callbacks happen async.
        # Let's switch to: store the latest value from each topic.
        pass # Logic implemented below directly with variable checks would be better if we had valid/invalid check
        
        # For this design, let's assume the callbacks update a "latest_val". 
        # But we need to handle the "OFF" case.
        # If member 2 stops publishing, we might be stuck. 
        # But Member 2 publishes repeatedly.
        # Let's simplify: We assume `safety_stop` is set by recent callbacks. 
        # To be purely reactive, we'll reset `safety_stop` to False and let the callbacks re-assert it?
        # No, that risks a race condition.
        # Correct approach: Maintain two boolean flags `stop_gesture_active` and `obstacle_active`.
        # Update them in callbacks.
        pass

    # Re-implementing logic with correct state maintenance
    
class DecisionNodeRobust(Node):
    def __init__(self):
        super().__init__('decision_node')
        # Parameters
        self.TARGET_DIST = 1.0 # m
        self.KP_LIN = 0.5
        self.KP_ANG = 1.0
        
        # State
        self.stop_gesture_active = False
        self.obstacle_active = False
        self.target_data = None # (angle, dist, conf)

        # Subs
        self.create_subscription(Bool, '/safety/stop_gesture', self.stop_cb, 10)
        self.create_subscription(Bool, '/safety/obstacle_flag', self.obs_cb, 10)
        from geometry_msgs.msg import Point
        self.create_subscription(Point, '/target', self.track_cb, 10)
        
        # Pubs
        self.pub_vel = self.create_publisher(Twist, '/cmd_vel', 10)
        self.pub_state = self.create_publisher(String, '/decision/state', 10)
        
        self.create_timer(0.1, self.loop)
        self.get_logger().info("Decision Node Started")

    def stop_cb(self, msg): self.stop_gesture_active = msg.data
    def obs_cb(self, msg): self.obstacle_active = msg.data
    def track_cb(self, msg): 
        # msg is Point (x=angle, y=dist, z=conf)
        self.target_data = [msg.x, msg.y, msg.z]

    def loop(self):
        cmd = Twist()
        state = "IDLE"

        # --- PRIORITY 1: SAFETY (Absolute Override) ---
        if self.stop_gesture_active or self.obstacle_active:
            state = "STOP"
            cmd.linear.x = 0.0
            cmd.angular.z = 0.0
            # Strictly zero.
            
        # --- PRIORITY 2: TRACKING ---
        elif self.target_data:
            angle, dist, conf = self.target_data
            
            if conf == 0:
                state = "SEARCH"
                # SEARCH: Angular only, Linear = 0
                cmd.linear.x = 0.0
                cmd.angular.z = 0.3 # Slow spin
            else:
                state = "FOLLOW"
                # PID / Proportional Control
                # Linear: try to keep dist at TARGET_DIST
                error_dist = dist - self.TARGET_DIST
                
                # Simple P-control
                if error_dist > 0:
                    v_lin = error_dist * self.KP_LIN
                    cmd.linear.x = min(v_lin, 0.5) # Cap speed
                else:
                    cmd.linear.x = 0.0 # Don't reverse, just stop
                    
                # Angular: keep angle at 0
                v_ang = angle * self.KP_ANG
                cmd.angular.z = max(min(v_ang, 1.0), -1.0) # Cap turn

        # --- PUBLISH ---
        self.pub_vel.publish(cmd)
        self.pub_state.publish(String(data=state))
        
        self.get_logger().info(f"State: {state} | Cmd: lx={cmd.linear.x:.2f} az={cmd.angular.z:.2f}", throttle_duration_sec=1.0)

def main():
    rclpy.init()
    node = DecisionNodeRobust()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
