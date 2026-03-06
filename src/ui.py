import pygame
import math
from src.config import WHITE, PANEL, MUTED, TARGET_FILL, TARGET_RING

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def fmt_time(seconds_left):
    s = max(0, int(math.ceil(seconds_left)))
    return f"{s // 60:02d}:{s % 60:02d}"

class Button:
    def __init__(self, rect, text, bg, fg=WHITE, hover_bg=(45, 45, 60)):
        self.rect = rect
        self.text = text
        self.bg = bg
        self.fg = fg
        self.hover_bg = hover_bg

    def draw(self, surf, font, mouse_pos):
        is_hover = self.rect.collidepoint(mouse_pos)
        pygame.draw.rect(surf, self.hover_bg if is_hover else self.bg, self.rect, border_radius=14)
        pygame.draw.rect(surf, (60, 60, 80), self.rect, width=2, border_radius=14)
        label = font.render(self.text, True, self.fg)
        surf.blit(label, label.get_rect(center=self.rect.center))

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)

class FloatingText:
    def __init__(self, text, pos, vel, life_ms, color):
        self.text = text
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(vel)
        self.life_ms = life_ms
        self.max_life = life_ms
        self.color = color

    def update(self, dt_ms):
        self.life_ms -= dt_ms
        self.pos += self.vel * (dt_ms / 1000.0)

    def draw(self, surf, font):
        if self.life_ms <= 0: return
        alpha = int(255 * clamp(self.life_ms / self.max_life, 0, 1))
        img = font.render(self.text, True, self.color)
        img.set_alpha(alpha)
        surf.blit(img, img.get_rect(center=(int(self.pos.x), int(self.pos.y))))

def draw_instruction_panel(surf, font, box_rect):
    pygame.draw.rect(surf, PANEL, box_rect, border_radius=18)
    pygame.draw.rect(surf, (60, 60, 80), box_rect, width=2, border_radius=18)
    lines = [
        "Goal: Hit targets before TTL expires",
        "Left Click: Shoot target",
        "ESC: Pause / Back to Menu",
        "Difficulty: Radius and TTL decrease over time"
    ]
    y = box_rect.y + 30
    for line in lines:
        surf.blit(font.render(line, True, WHITE), (box_rect.x + 30, y))
        y += 40

def draw_target(surf, target):
    pygame.draw.circle(surf, TARGET_FILL, (int(target.center.x), int(target.center.y)), target.radius)
    pygame.draw.circle(surf, TARGET_RING, (int(target.center.x), int(target.center.y)), target.radius, 2)