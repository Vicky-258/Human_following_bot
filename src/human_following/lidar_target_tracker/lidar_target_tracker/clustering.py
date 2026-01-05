from .utils import euclidean_distance, compute_centroid


class Cluster:
    def __init__(self, points):
        self.points = points
        self.centroid = compute_centroid(points)
        self.size = len(points)


def cluster_points(points, distance_threshold=0.25, min_points=3):
    """
    Sequential distance-based clustering.

    points : list of (x, y) points (ordered by LiDAR angle)
    distance_threshold : max distance between consecutive points
    min_points : minimum points required to form a valid cluster
    """

    clusters = []
    current_cluster = []

    for point in points:
        if not current_cluster:
            current_cluster.append(point)
        else:
            prev_point = current_cluster[-1]
            dist = euclidean_distance(prev_point, point)

            if dist <= distance_threshold:
                current_cluster.append(point)
            else:
                if len(current_cluster) >= min_points:
                    clusters.append(Cluster(current_cluster))
                current_cluster = [point]

    # Add the last cluster if valid
    if len(current_cluster) >= min_points:
        clusters.append(Cluster(current_cluster))

    return clusters
