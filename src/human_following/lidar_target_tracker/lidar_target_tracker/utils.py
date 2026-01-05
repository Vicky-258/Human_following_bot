import math


def polar_to_cartesian(r, theta):
    """
    Convert polar coordinates to Cartesian.
    r     : distance (meters)
    theta : angle (radians)
    """
    x = r * math.cos(theta)
    y = r * math.sin(theta)
    return x, y


def euclidean_distance(p1, p2):
    """
    Compute Euclidean distance between two points.
    p1, p2 : (x, y)
    """
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)


def compute_centroid(points):
    """
    Compute centroid of a list of (x, y) points.
    """
    if not points:
        return None

    sum_x = sum(p[0] for p in points)
    sum_y = sum(p[1] for p in points)

    cx = sum_x / len(points)
    cy = sum_y / len(points)

    return (cx, cy)


def cartesian_to_polar(x, y):
    """
    Convert Cartesian coordinates to polar.
    Returns (distance, angle)
    """
    r = math.sqrt(x**2 + y**2)
    theta = math.atan2(y, x)
    return r, theta
