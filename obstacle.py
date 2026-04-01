import pygame
import random


class Obstacle:
    TYPES = {
        "crater": {
            "width": 60, "height": 20, "color": (80, 70, 60),
            "action": "jump", "label": "Crater"
        },
        "rock": {
            "width": 40, "height": 45, "color": (130, 120, 110),
            "action": "jump", "label": "Rock"
        },
        "low_ceiling": {
            "width": 80, "height": 30, "color": (100, 90, 85),
            "action": "crouch", "label": "Low Ceiling"
        },
        "alien": {
            "width": 35, "height": 40, "color": (80, 200, 80),
            "action": "jump", "label": "Alien"
        },
        "laser": {
            "width": 70, "height": 8, "color": (255, 50, 50),
            "action": "crouch", "label": "Laser"
        },
    }

    def __init__(self, obs_type, x, ground_y):
        info = self.TYPES[obs_type]
        self.type = obs_type
        self.width = info["width"]
        self.height = info["height"]
        self.color = info["color"]
        self.action = info["action"]
        self.label = info["label"]
        self.x = x
        self.ground_y = ground_y

        # Position depends on type
        if obs_type == "low_ceiling":
            self.y = ground_y - 70  # hangs from above
        elif obs_type == "laser":
            self.y = ground_y - 35  # mid-height beam
        elif obs_type == "crater":
            self.y = ground_y - 5  # in the ground
        else:
            self.y = ground_y - self.height  # sitting on ground

        self.active = True
        self.combo_shown = False
        self.combo_resolved = False
        self.passed = False

        # Visual effects
        self.glow_timer = 0

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def update(self, scroll_speed):
        self.x -= scroll_speed
        self.glow_timer += 1

    def draw(self, surface):
        if not self.active:
            return

        if self.type == "crater":
            self._draw_crater(surface)
        elif self.type == "rock":
            self._draw_rock(surface)
        elif self.type == "low_ceiling":
            self._draw_ceiling(surface)
        elif self.type == "alien":
            self._draw_alien(surface)
        elif self.type == "laser":
            self._draw_laser(surface)

    def _draw_crater(self, surface):
        r = self.rect
        # Dark pit
        pygame.draw.ellipse(surface, (30, 25, 20), r)
        pygame.draw.ellipse(surface, self.color, r, 2)

    def _draw_rock(self, surface):
        r = self.rect
        points = [
            (r.x + 5, r.bottom),
            (r.x, r.bottom - 10),
            (r.x + 8, r.top + 5),
            (r.x + 20, r.top),
            (r.x + 35, r.top + 8),
            (r.x + r.width, r.bottom - 5),
            (r.x + r.width - 5, r.bottom),
        ]
        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.polygon(surface, (160, 150, 140), points, 2)

    def _draw_ceiling(self, surface):
        r = self.rect
        # Stalactite-like ceiling
        pygame.draw.rect(surface, self.color, r)
        # Jagged bottom edge
        for i in range(0, r.width, 10):
            h = random.Random(i + int(self.x)).randint(5, 15)
            pygame.draw.polygon(surface, self.color, [
                (r.x + i, r.bottom),
                (r.x + i + 5, r.bottom + h),
                (r.x + i + 10, r.bottom),
            ])

    def _draw_alien(self, surface):
        r = self.rect
        # Body
        pygame.draw.ellipse(surface, self.color, (r.x + 5, r.y + 10, 25, 30))
        # Head
        pygame.draw.ellipse(surface, (100, 220, 100), (r.x + 8, r.y, 20, 18))
        # Eyes
        pygame.draw.circle(surface, (0, 0, 0), (r.x + 14, r.y + 8), 3)
        pygame.draw.circle(surface, (0, 0, 0), (r.x + 22, r.y + 8), 3)

    def _draw_laser(self, surface):
        r = self.rect
        # Glow effect
        glow_alpha = abs((self.glow_timer % 30) - 15) / 15.0
        glow_color = (255, int(50 + 100 * glow_alpha), int(50 + 50 * glow_alpha))
        # Beam
        pygame.draw.rect(surface, glow_color, r)
        # Bright center
        center_rect = pygame.Rect(r.x, r.y + 2, r.width, 4)
        pygame.draw.rect(surface, (255, 200, 200), center_rect)
        # Emitters
        pygame.draw.circle(surface, (200, 200, 200), (r.x, r.centery), 6)
        pygame.draw.circle(surface, (200, 200, 200), (r.right, r.centery), 6)

    def is_offscreen(self):
        return self.x + self.width < -50
