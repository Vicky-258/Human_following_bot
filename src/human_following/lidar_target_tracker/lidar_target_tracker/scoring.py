def clamp(val, lo=0.0, hi=1.0):
    return max(lo, min(hi, val))


def score_track(track,
                min_speed=0.1,
                max_speed=1.5,
                min_age=3,
                max_missed=2):
    """
    Compute a human-likeness score for a tracked cluster.

    track.speed   : scalar speed (m/s)
    track.age     : number of frames observed
    track.missed  : consecutive frames not seen
    """

    # 1) Speed score: humans move within a band
    if track.speed < min_speed:
        speed_score = 0.0
    elif track.speed > max_speed:
        speed_score = 0.2
    else:
        speed_score = 1.0

    # 2) Age score: longer persistence = more likely real target
    age_score = clamp(track.age / float(min_age))

    # 3) Miss penalty: disappearing targets are less reliable
    miss_score = 0.0 if track.missed > max_missed else 1.0

    # Weighted sum (tune if needed)
    score = (
        0.5 * speed_score +
        0.3 * age_score +
        0.2 * miss_score
    )

    return clamp(score)


def score_tracks(tracks):
    """
    Assign scores to all tracks.
    """
    for t in tracks:
        t.score = score_track(t)
    return tracks
