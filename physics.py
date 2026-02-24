import math

class Projectile:
    def __init__(self, v0, theta, g=9.8):
        """
        Initializes a projectile.
        :param v0: Initial velocity
        :param theta: Angle in degrees
        :param g: Gravity
        """
        self.v0 = v0
        self.theta_rad = math.radians(theta)
        self.g = g

    def get_position(self, t):
        """
        Calculates (x, y) position at time t.
        x = v0 * cos(theta) * t
        y = v0 * sin(theta) * t - 0.5 * g * t^2
        """
        x = self.v0 * math.cos(self.theta_rad) * t
        y = self.v0 * math.sin(self.theta_rad) * t - 0.5 * self.g * (t**2)
        return x, max(0, y)  # Projectile shouldn't go below ground

    def get_total_time(self):
        """
        Calculates total flight time until y returns to 0.
        y = 0 when t = (2 * v0 * sin(theta)) / g
        """
        if self.g == 0:
            return float('inf')
        return (2 * self.v0 * math.sin(self.theta_rad)) / self.g

    def get_max_distance(self):
        """
        Calculates max horizontal distance.
        R = (v0^2 * sin(2*theta)) / g
        """
        if self.g == 0:
            return float('inf')
        return (self.v0**2 * math.sin(2 * self.theta_rad)) / self.g
