from .utils import euclidean_distance


class TrackedCluster:
    def __init__(self, cluster_id, centroid):
        self.id = cluster_id
        self.centroid = centroid
        self.prev_centroid = centroid
        self.velocity = (0.0, 0.0)
        self.speed = 0.0
        self.age = 1
        self.missed = 0  # frames not seen


def track_clusters(current_clusters, previous_tracks, dt=0.1, match_threshold=0.5):
    """
    Match current clusters to previous tracks using nearest-centroid rule.
    Computes velocity and maintains track history.
    """

    tracks = []
    used_prev_ids = set()

    next_id = 0 if not previous_tracks else max(t.id for t in previous_tracks) + 1

    for cluster in current_clusters:
        best_track = None
        best_dist = float('inf')

        for track in previous_tracks:
            if track.id in used_prev_ids:
                continue

            d = euclidean_distance(cluster.centroid, track.centroid)
            if d < best_dist and d <= match_threshold:
                best_dist = d
                best_track = track

        if best_track:
            # Update existing track
            vx = (cluster.centroid[0] - best_track.centroid[0]) / dt
            vy = (cluster.centroid[1] - best_track.centroid[1]) / dt
            speed = (vx**2 + vy**2) ** 0.5

            best_track.prev_centroid = best_track.centroid
            best_track.centroid = cluster.centroid
            best_track.velocity = (vx, vy)
            best_track.speed = speed
            best_track.age += 1
            best_track.missed = 0

            tracks.append(best_track)
            used_prev_ids.add(best_track.id)

        else:
            # Create new track
            new_track = TrackedCluster(next_id, cluster.centroid)
            tracks.append(new_track)
            next_id += 1

    # Handle tracks that disappeared
    for track in previous_tracks:
        if track.id not in used_prev_ids:
            track.missed += 1
            tracks.append(track)

    return tracks
