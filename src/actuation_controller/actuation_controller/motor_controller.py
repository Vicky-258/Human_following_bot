import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

class SimpleMotorController(Node):
    """
    This node has zero authority. It only executes commands.
    It listens to /cmd_vel and converts it to motor signals.
    """

    def __init__(self):
        super().__init__('motor_controller')
        
        # Subscribe ONLY to /cmd_vel
        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.cmd_vel_callback,
            10
        )
        self.subscription  # prevent unused variable warning

        self.get_logger().info("Actuation Module Started. Ready to execute commands.")
        self.get_logger().info("WARNING: Hardware interface is STUBBED.")

    def cmd_vel_callback(self, msg):
        """
        Callback for velocity commands.
        Directly executes the command without modification or safety checks.
        """
        linear = msg.linear.x
        angular = msg.angular.z

        # Log the command
        self.get_logger().info(f"Received Command -> Linear: {linear:.2f}, Angular: {angular:.2f}")

        # Convert to motor signals (Differential Drive Kinematics)
        # Assuming arbitrary wheel base and radius for demonstration
        left_motor_speed, right_motor_speed = self.calculate_motor_speeds(linear, angular)

        # STUB: Send to hardware
        self.send_to_hardware(left_motor_speed, right_motor_speed)

    def calculate_motor_speeds(self, linear, angular):
        # Simple differential drive model
        # left = v - (w * L / 2)
        # right = v + (w * L / 2)
        # L = distance between wheels (assumed 0.5m)
        
        L = 0.5 
        left = linear - (angular * L / 2.0)
        right = linear + (angular * L / 2.0)
        
        return left, right

    def send_to_hardware(self, left, right):
        """
        Stubbed hardware interface.
        In a real system, this would write to Serial/I2C/PWM.
        MEMBER 1: Implement your Arduino Serial Protocol here.
        Example:
        """
        # cmd_str = f"L:{left:.2f},R:{right:.2f}\n"
        # self.serial_port.write(cmd_str.encode())
        self.get_logger().info(f"Writing to Hardware (Stub): L={left:.2f}, R={right:.2f}")

def main(args=None):
    rclpy.init(args=args)
    node = SimpleMotorController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
