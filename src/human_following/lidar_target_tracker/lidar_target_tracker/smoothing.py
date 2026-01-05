class ExponentialSmoother:
    def __init__(self, alpha=0.3):
        """
        alpha : smoothing factor (0 < alpha <= 1)
        lower alpha  -> smoother but slower response
        higher alpha -> faster but noisier
        """
        self.alpha = alpha
        self.prev_value = None

    def reset(self):
        self.prev_value = None

    def update(self, value):
        """
        Apply exponential smoothing.
        """
        if self.prev_value is None:
            self.prev_value = value
            return value

        smoothed = (
            self.alpha * value +
            (1.0 - self.alpha) * self.prev_value
        )
        self.prev_value = smoothed
        return smoothed
