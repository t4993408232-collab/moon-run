import pygame
import math


class UI:
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.font_small = None
        self.font_medium = None
        self.font_large = None
        self.font_title = None
        self._init_fonts()

    def _init_fonts(self):
        self.font_small = pygame.font.Font(None, 24)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_large = pygame.font.Font(None, 52)
        self.font_title = pygame.font.Font(None, 80)

    def draw_lives(self, surface, lives):
        x = 20
        y = 15
        for i in range(3):
            color = (255, 80, 80) if i < lives else (60, 40, 40)
            # Heart shape
            pygame.draw.circle(surface, color, (x + i * 35 + 8, y + 5), 7)
            pygame.draw.circle(surface, color, (x + i * 35 + 18, y + 5), 7)
            pygame.draw.polygon(surface, color, [
                (x + i * 35, y + 8),
                (x + i * 35 + 13, y + 22),
                (x + i * 35 + 26, y + 8),
            ])

    def draw_score(self, surface, score):
        text = self.font_medium.render(f"Score: {score}", True, (255, 255, 255))
        surface.blit(text, (self.screen_width - text.get_width() - 20, 15))

    def draw_level_info(self, surface, level_num, level_name, chapter):
        text = self.font_small.render(
            f"Level {level_num} - {chapter}: {level_name}", True, (180, 180, 200)
        )
        surface.blit(text, (self.screen_width // 2 - text.get_width() // 2, 10))

    def draw_level_progress(self, surface, progress):
        """progress: 0.0 to 1.0"""
        bar_width = 200
        bar_height = 6
        x = self.screen_width // 2 - bar_width // 2
        y = 35
        # Background
        pygame.draw.rect(surface, (40, 40, 60), (x, y, bar_width, bar_height))
        # Fill
        fill_w = int(bar_width * min(progress, 1.0))
        if fill_w > 0:
            pygame.draw.rect(surface, (100, 180, 255), (x, y, fill_w, bar_height))

    def draw_countdown(self, surface, seconds_left, max_seconds):
        """For the final level countdown timer."""
        frac = seconds_left / max_seconds
        bar_width = 300
        bar_height = 12
        x = self.screen_width // 2 - bar_width // 2
        y = self.screen_height - 40

        # Pulsing effect when low
        color = (255, 200, 0)
        if frac < 0.3:
            pulse = abs(math.sin(pygame.time.get_ticks() * 0.008))
            color = (255, int(50 + 150 * pulse), 0)

        pygame.draw.rect(surface, (40, 20, 20), (x, y, bar_width, bar_height))
        fill_w = int(bar_width * frac)
        if fill_w > 0:
            pygame.draw.rect(surface, color, (x, y, fill_w, bar_height))

        text = self.font_small.render(f"SHIP EXPLODES IN: {seconds_left:.1f}s", True, color)
        surface.blit(text, (x + bar_width // 2 - text.get_width() // 2, y - 22))

    def draw_highscore(self, surface, highscore):
        text = self.font_small.render(f"Best: {highscore}", True, (150, 150, 170))
        surface.blit(text, (self.screen_width - text.get_width() - 20, 45))

    # === SCREENS ===

    def draw_title_screen(self, surface, highscore):
        surface.fill((5, 5, 25))

        # Stars
        import random
        rng = random.Random(42)
        for _ in range(80):
            x = rng.randint(0, self.screen_width)
            y = rng.randint(0, self.screen_height)
            brightness = rng.randint(100, 255)
            pygame.draw.circle(surface, (brightness, brightness, brightness), (x, y), 1)

        # Moon
        pygame.draw.circle(surface, (200, 195, 185), (self.screen_width - 120, 80), 60)
        pygame.draw.circle(surface, (180, 175, 165), (self.screen_width - 140, 70), 15)
        pygame.draw.circle(surface, (170, 165, 155), (self.screen_width - 100, 90), 10)

        # Title
        title = self.font_title.render("MOON RUN", True, (255, 255, 255))
        title_rect = title.get_rect(center=(self.screen_width // 2, 120))
        # Glow
        glow = self.font_title.render("MOON RUN", True, (100, 150, 255))
        surface.blit(glow, (title_rect.x + 2, title_rect.y + 2))
        surface.blit(title, title_rect)

        # Subtitle
        sub = self.font_medium.render("Auto-Runner + QTE", True, (150, 150, 200))
        surface.blit(sub, sub.get_rect(center=(self.screen_width // 2, 175)))

        # Instructions
        pulse = abs(math.sin(pygame.time.get_ticks() * 0.003))
        alpha = int(150 + 105 * pulse)
        start_text = self.font_medium.render("Press ENTER to Start", True, (alpha, alpha, alpha))
        surface.blit(start_text, start_text.get_rect(center=(self.screen_width // 2, 280)))

        # Controls hint
        hint1 = self.font_small.render("Press the right key to dodge obstacles!", True, (130, 130, 160))
        surface.blit(hint1, hint1.get_rect(center=(self.screen_width // 2, 330)))

        if highscore > 0:
            hs = self.font_small.render(f"High Score: {highscore}", True, (200, 200, 100))
            surface.blit(hs, hs.get_rect(center=(self.screen_width // 2, 370)))

    def draw_level_intro(self, surface, level_num, level_name, chapter, chapter_num):
        surface.fill((5, 5, 25))

        # Chapter
        ch_text = self.font_medium.render(f"Chapter {chapter_num}: {chapter}", True, (100, 150, 255))
        surface.blit(ch_text, ch_text.get_rect(center=(self.screen_width // 2, 140)))

        # Level
        lv_text = self.font_large.render(f"Level {level_num}", True, (255, 255, 255))
        surface.blit(lv_text, lv_text.get_rect(center=(self.screen_width // 2, 190)))

        # Name
        nm_text = self.font_medium.render(level_name, True, (200, 200, 220))
        surface.blit(nm_text, nm_text.get_rect(center=(self.screen_width // 2, 240)))

        # Ready
        pulse = abs(math.sin(pygame.time.get_ticks() * 0.003))
        alpha = int(120 + 135 * pulse)
        ready = self.font_small.render("Press ENTER when ready", True, (alpha, alpha, alpha))
        surface.blit(ready, ready.get_rect(center=(self.screen_width // 2, 320)))

    def draw_game_over(self, surface, score, level_num):
        # Darken
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        title = self.font_title.render("GAME OVER", True, (255, 60, 60))
        surface.blit(title, title.get_rect(center=(self.screen_width // 2, 130)))

        info = self.font_medium.render(f"Level {level_num} | Score: {score}", True, (200, 200, 220))
        surface.blit(info, info.get_rect(center=(self.screen_width // 2, 200)))

        pulse = abs(math.sin(pygame.time.get_ticks() * 0.003))
        alpha = int(120 + 135 * pulse)
        retry = self.font_medium.render("Press ENTER to Retry", True, (alpha, alpha, alpha))
        surface.blit(retry, retry.get_rect(center=(self.screen_width // 2, 280)))

        esc = self.font_small.render("ESC - Main Menu", True, (130, 130, 160))
        surface.blit(esc, esc.get_rect(center=(self.screen_width // 2, 330)))

    def draw_level_complete(self, surface, level_num, score, bonus, perfect):
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        title = self.font_large.render("LEVEL COMPLETE!", True, (100, 255, 100))
        surface.blit(title, title.get_rect(center=(self.screen_width // 2, 120)))

        sc = self.font_medium.render(f"Score: {score}", True, (255, 255, 255))
        surface.blit(sc, sc.get_rect(center=(self.screen_width // 2, 180)))

        if perfect:
            pf = self.font_medium.render("PERFECT! x2 Bonus!", True, (255, 255, 100))
            surface.blit(pf, pf.get_rect(center=(self.screen_width // 2, 220)))

        if bonus > 0:
            bn = self.font_small.render(f"+{bonus} bonus points", True, (200, 200, 100))
            surface.blit(bn, bn.get_rect(center=(self.screen_width // 2, 255)))

        pulse = abs(math.sin(pygame.time.get_ticks() * 0.003))
        alpha = int(120 + 135 * pulse)
        cont = self.font_medium.render("Press ENTER to continue", True, (alpha, alpha, alpha))
        surface.blit(cont, cont.get_rect(center=(self.screen_width // 2, 310)))

    def draw_victory(self, surface, total_score):
        surface.fill((5, 5, 30))

        # Stars celebration
        import random
        rng = random.Random(int(pygame.time.get_ticks() * 0.01))
        for _ in range(100):
            x = rng.randint(0, self.screen_width)
            y = rng.randint(0, self.screen_height)
            c = rng.choice([(255, 255, 100), (100, 255, 100), (100, 200, 255), (255, 150, 255)])
            pygame.draw.circle(surface, c, (x, y), rng.randint(1, 3))

        title = self.font_title.render("YOU ESCAPED!", True, (255, 255, 100))
        surface.blit(title, title.get_rect(center=(self.screen_width // 2, 100)))

        sub = self.font_large.render("The Moon is behind you.", True, (200, 200, 255))
        surface.blit(sub, sub.get_rect(center=(self.screen_width // 2, 170)))

        sc = self.font_large.render(f"Final Score: {total_score}", True, (255, 255, 255))
        surface.blit(sc, sc.get_rect(center=(self.screen_width // 2, 240)))

        pulse = abs(math.sin(pygame.time.get_ticks() * 0.003))
        alpha = int(120 + 135 * pulse)
        ret = self.font_medium.render("Press ENTER for Main Menu", True, (alpha, alpha, alpha))
        surface.blit(ret, ret.get_rect(center=(self.screen_width // 2, 330)))
