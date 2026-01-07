import rclpy
import serial
import time
from rclpy.node import Node
from geometry_msgs.msg import Twist

class SimpleMotorController(Node):
    """
    This node has zero authority. It only executes commands.
    It listens to /cmd_vel and converts it to motor signals.
    """

    def __init__(self):
        super().__init__('motor_controller')

        # Parameters
        self.declare_parameter('serial_port', '/dev/ttyACM0')
        self.declare_parameter('baud_rate', 115200)

        self.serial_port_name = self.get_parameter('serial_port').get_parameter_value().string_value
        self.baud_rate = self.get_parameter('baud_rate').get_parameter_value().integer_value

        # Serial Connection
        self.ser = None
        try:
            self.ser = serial.Serial(self.serial_port_name, self.baud_rate, timeout=1.0)
            self.get_logger().info(f"Connected to Serial Port: {self.serial_port_name} at {self.baud_rate}")
        except serial.SerialException as e:
            self.get_logger().error(f"Failed to connect to serial port {self.serial_port_name}: {e}")
            self.get_logger().warn("Running in STUB mode (Hardware not connected)")

        # Subscribe ONLY to /cmd_vel
        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.cmd_vel_callback,
            10
        )
        
        self.get_logger().info("Actuation Module Started. Ready to execute commands.")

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
        Sends motor commands to the hardware via Serial.
        Protocol: "L:<left>,R:<right>\\n"
        """
        if self.ser and self.ser.is_open:
            try:
                cmd_str = f"L:{left:.2f},R:{right:.2f}\n"
                self.ser.write(cmd_str.encode('utf-8'))
            except serial.SerialException as e:
                self.get_logger().error(f"Serial write failed: {e}")
        else:
            # Fallback for debugging/stub
            self.get_logger().debug(f"Writing to Hardware (Stub/Disconnected): L={left:.2f}, R={right:.2f}")

    def destroy_node(self):
        if self.ser and self.ser.is_open:
            self.ser.close()
            self.get_logger().info("Serial port closed")
        super().destroy_node()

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
