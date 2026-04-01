import pygame
import random
import time
import math


# Key pool for combos — single key picked from this pool each time
KEY_POOL = [
    (pygame.K_w, "W"), (pygame.K_a, "A"), (pygame.K_s, "S"), (pygame.K_d, "D"),
    (pygame.K_q, "Q"), (pygame.K_e, "E"), (pygame.K_j, "J"), (pygame.K_k, "K"),
    (pygame.K_l, "L"), (pygame.K_f, "F"), (pygame.K_h, "H"),
    (pygame.K_z, "Z"), (pygame.K_x, "X"), (pygame.K_c, "C"),
    (pygame.K_v, "V"), (pygame.K_b, "B"), (pygame.K_n, "N"), (pygame.K_m, "M"),
]


class ComboSystem:
    def __init__(self):
        self.current_combo = None  # (keycode, name)
        self.active = False
        self.time_limit = 2.0
        self.start_time = 0
        self.result = None  # "success", "fail", None
        self.result_timer = 0
        self.last_combo = None

        # Visual
        self.shake_offset = 0
        self.flash_alpha = 0

    def generate(self, time_limit=2.0):
        """Generate a new random single key that differs from the last one."""
        self.time_limit = time_limit
        while True:
            key = random.choice(KEY_POOL)
            if key != self.last_combo:
                break

        self.current_combo = key
        self.last_combo = key
        self.active = True
        self.start_time = time.time()
        self.result = None

    def get_time_remaining(self):
        if not self.active:
            return 0
        elapsed = time.time() - self.start_time
        return max(0, self.time_limit - elapsed)

    def get_time_fraction(self):
        """Returns 1.0 = full time, 0.0 = time's up."""
        if not self.active:
            return 0
        return self.get_time_remaining() / self.time_limit

    def check_input(self, pressed_keys):
        """Check if the correct key is being pressed. Returns 'success', 'fail', or None."""
        if not self.active or self.current_combo is None:
            return None

        # Time's up
        if self.get_time_remaining() <= 0:
            self.active = False
            self.result = "fail"
            self.result_timer = 40
            self.shake_offset = 10
            return "fail"

        key = self.current_combo[0]

        if pressed_keys[key]:
            self.active = False
            self.result = "success"
            self.result_timer = 30
            self.flash_alpha = 255
            return "success"

        return None

    def update(self):
        if self.result_timer > 0:
            self.result_timer -= 1
        if self.shake_offset > 0:
            self.shake_offset = max(0, self.shake_offset - 1)
        if self.flash_alpha > 0:
            self.flash_alpha = max(0, self.flash_alpha - 15)

    def draw(self, surface, screen_width):
        """Draw the combo prompt on screen."""
        if not self.active and self.result is None:
            return
        if not self.active and self.result_timer <= 0:
            return

        center_x = screen_width // 2

        if self.active and self.current_combo:
            key_name = self.current_combo[1]
            combo_text = f"[ {key_name} ]"

            # Timer bar
            frac = self.get_time_fraction()
            bar_width = 200
            bar_height = 8
            bar_x = center_x - bar_width // 2
            bar_y = 130

            # Bar background
            pygame.draw.rect(surface, (40, 40, 60), (bar_x, bar_y, bar_width, bar_height))
            # Bar fill — color changes from green to red
            r = int(255 * (1 - frac))
            g = int(255 * frac)
            fill_w = int(bar_width * frac)
            if fill_w > 0:
                pygame.draw.rect(surface, (r, g, 0), (bar_x, bar_y, fill_w, bar_height))

            # Combo text
            font_big = pygame.font.Font(None, 72)

            # Shake effect
            shake_x = int(math.sin(pygame.time.get_ticks() * 0.05) * self.shake_offset)

            # Urgency: pulsate when time is low
            scale = 1.0
            if frac < 0.3:
                scale = 1.0 + 0.1 * abs(math.sin(pygame.time.get_ticks() * 0.01))

            text_surface = font_big.render(combo_text, True, (255, 255, 255))
            if scale != 1.0:
                new_w = int(text_surface.get_width() * scale)
                new_h = int(text_surface.get_height() * scale)
                text_surface = pygame.transform.scale(text_surface, (new_w, new_h))

            text_rect = text_surface.get_rect(center=(center_x + shake_x, 100))

            # Shadow
            shadow = font_big.render(combo_text, True, (0, 0, 0))
            if scale != 1.0:
                shadow = pygame.transform.scale(shadow, (text_surface.get_width(), text_surface.get_height()))
            shadow_rect = shadow.get_rect(center=(center_x + shake_x + 2, 102))
            surface.blit(shadow, shadow_rect)
            surface.blit(text_surface, text_rect)

        # Result feedback
        if self.result and self.result_timer > 0:
            font = pygame.font.Font(None, 48)
            if self.result == "success":
                text = font.render("OK!", True, (100, 255, 100))
            else:
                text = font.render("MISS!", True, (255, 80, 80))
            rect = text.get_rect(center=(center_x, 160))
            surface.blit(text, rect)

        # Flash effect on success
        if self.flash_alpha > 0:
            flash = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            flash.fill((255, 255, 255, min(self.flash_alpha, 60)))
            surface.blit(flash, (0, 0))
