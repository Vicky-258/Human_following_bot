# Actuation Controller

This package is responsible for the **Actuation** layer of the robot.
It adheres to the strict principle of **Zero Authority**.

## Role & Responsibility

*   **Input**: `/cmd_vel` (geometry_msgs/Twist)
*   **Output**: Motor control signals (Stubbed)
*   **Logic**: Pure execution. No decision making. No safety checks. No sensors.

## Nodes

### `motor_controller`

*   Subscribes to `/cmd_vel`.
*   Converts linear/angular velocity to differential drive motor speeds.
*   "Writes" to a stubbed hardware interface.

## Limitations

*   **Hardware Stub**: Due to time constraints, the actual serial/GPIO communication is stubbed out. The node calculates the values but does not drive physical pins.
*   **Safety**: Safety is assumed to be handled by the upstream **Decision** module. This node will execute UNSAFE commands if they are sent.

## Usage

```bash
ros2 run actuation_controller motor_controller
```
