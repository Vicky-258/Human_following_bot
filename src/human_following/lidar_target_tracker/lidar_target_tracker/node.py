import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Point

from .utils import polar_to_cartesian, cartesian_to_polar
from .clustering import cluster_points
from .tracking import track_clusters
from .scoring import score_tracks
from .smoothing import ExponentialSmoother


class LidarTargetTracker(Node):

    def __init__(self):
        super().__init__('lidar_target_tracker')

        # ROS interfaces
        self.subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )

        self.publisher = self.create_publisher(
            Point,
            '/target',
            10
        )

        # Track memory
        self.previous_tracks = []

        # Smoothers
        self.angle_smoother = ExponentialSmoother(alpha=0.3)
        self.distance_smoother = ExponentialSmoother(alpha=0.3)

        self.get_logger().info("Lidar Target Tracker Node Started")

    def scan_callback(self, scan_msg):
        points = []

        # 1️⃣ Polar → Cartesian
        for i, r in enumerate(scan_msg.ranges):
            if r <= 0.0 or r == float('inf'):
                continue

            theta = scan_msg.angle_min + i * scan_msg.angle_increment
            x, y = polar_to_cartesian(r, theta)
            points.append((x, y))

        # 2️⃣ Clustering
        clusters = cluster_points(points)

        if not clusters:
            self.publish_no_target()
            return

        # 3️⃣ Tracking
        tracks = track_clusters(clusters, self.previous_tracks)
        self.previous_tracks = tracks

        # 4️⃣ Scoring
        tracks = score_tracks(tracks)

        # 5️⃣ Target selection (highest score)
        best_track = max(tracks, key=lambda t: t.score)

        # DEBUG: always publish best track
    # if best_track.score < 0.3:
    #     self.publish_no_target()
    #     return


        # 6️⃣ Compute output
        cx, cy = best_track.centroid
        distance, angle = cartesian_to_polar(cx, cy)

        # 7️⃣ Smoothing
        angle = self.angle_smoother.update(angle)
        distance = self.distance_smoother.update(distance)

        # 8️⃣ Publish
        msg = Point()
        msg.x = angle          # radians
        msg.y = distance       # meters
        msg.z = best_track.score  # confidence (0–1)

        self.publisher.publish(msg)

    def publish_no_target(self):
        msg = Point()
        msg.x = 0.0
        msg.y = 0.0
        msg.z = 0.0
        self.publisher.publish(msg)

        self.angle_smoother.reset()
        self.distance_smoother.reset()


def main(args=None):
    rclpy.init(args=args)
    node = LidarTargetTracker()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
