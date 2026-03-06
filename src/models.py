import pygame
from dataclasses import dataclass, field

def distance_sq(a, b):
    return (a[0] - b[0])**2 + (a[1] - b[1])**2

class Settings:
    def __init__(self):
        self.duration_s = 60
        self.difficulty = 1  # 0: Easy, 1: Normal, 2: Hard
        self.set_difficulty(1) # Khởi tạo mặc định ở mức Normal

    def adjust_duration(self, delta):
        self.duration_s = max(10, min(90, self.duration_s + delta))

    def adjust_radius(self, delta):
        self.start_radius = max(10, min(60, self.start_radius + delta))

    def adjust_ttl(self, delta):
        self.start_ttl_ms = max(300, min(2000, self.start_ttl_ms + delta))

    def set_difficulty(self, level):
        """Tự động thiết lập Rad và TTL dựa trên chế độ"""
        self.difficulty = level
        if level == 0:   # Easy: Mục tiêu to, xuất hiện lâu, giảm chậm
            self.start_radius, self.start_ttl_ms = 44, 1500
            self.min_radius, self.min_ttl_ms = 20, 800
        elif level == 1: # Normal: Mức độ cân bằng
            self.start_radius, self.start_ttl_ms = 34, 1200
            self.min_radius, self.min_ttl_ms = 14, 450
        elif level == 2: # Hard: Mục tiêu nhỏ, biến mất cực nhanh
            self.start_radius, self.start_ttl_ms = 24, 900
            self.min_radius, self.min_ttl_ms = 10, 250

    def get_difficulty_at(self, t_norm):
        r = self.start_radius + (self.min_radius - self.start_radius) * t_norm
        ttl = self.start_ttl_ms + (self.min_ttl_ms - self.start_ttl_ms) * t_norm
        return int(r), int(ttl)

@dataclass
class Target:
    center: pygame.Vector2
    radius: int
    ttl_ms: int
    spawned_at_ms: int

    def time_alive(self, now_ms):
        return now_ms - self.spawned_at_ms

    def is_expired(self, now_ms):
        return self.time_alive(now_ms) >= self.ttl_ms

    def contains_point(self, p):
        return distance_sq((self.center.x, self.center.y), p) <= self.radius**2

@dataclass
class SessionStats:
    score: int = 0
    hits: int = 0
    misses: int = 0
    reaction_times: list = field(default_factory=list)

    @property
    def accuracy(self):
        total = self.hits + self.misses
        return (self.hits / total * 100.0) if total > 0 else 0.0

    @property
    def avg_reaction(self):
        return sum(self.reaction_times) / len(self.reaction_times) if self.reaction_times else 0.0