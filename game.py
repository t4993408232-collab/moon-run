import pygame
import sys
import math
import random
import time
import os
from player import Player
from obstacle import Obstacle
from combo import ComboSystem
from level import Level
from ui import UI


WIDTH, HEIGHT = 800, 400
GROUND_Y = 340
FPS = 60

# High score file
HIGHSCORE_FILE = os.path.join(os.path.dirname(__file__), "highscore.txt")


class Game:
    STATE_TITLE = "title"
    STATE_LEVEL_INTRO = "level_intro"
    STATE_PLAYING = "playing"
    STATE_GAME_OVER = "game_over"
    STATE_LEVEL_COMPLETE = "level_complete"
    STATE_VICTORY = "victory"

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Moon Run")
        self.clock = pygame.time.Clock()

        self.player = Player(100, GROUND_Y)
        self.combo = ComboSystem()
        self.ui = UI(WIDTH, HEIGHT)

        self.state = self.STATE_TITLE
        self.current_level_num = 1
        self.level = None
        self.score = 0
        self.level_score = 0
        self.hits_this_level = 0
        self.level_bonus = 0

        # Scrolling
        self.camera_x = 0

        # Background elements
        self.stars = self._generate_stars()
        self.ground_particles = []

        # Countdown for final level
        self.countdown = 0
        self.countdown_max = 0

        # Approach detection
        self.combo_trigger_distance = 450
        self.current_obstacle_index = 0

        self.highscore = self._load_highscore()

    def _generate_stars(self):
        rng = random.Random(123)
        stars = []
        for _ in range(60):
            stars.append((
                rng.randint(0, WIDTH * 3),
                rng.randint(0, GROUND_Y - 40),
                rng.randint(1, 2),
                rng.randint(100, 255)
            ))
        return stars

    def _load_highscore(self):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                return int(f.read().strip())
        except (FileNotFoundError, ValueError):
            return 0

    def _save_highscore(self):
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(self.highscore))

    def start_level(self, level_num):
        self.current_level_num = level_num
        self.level = Level(level_num, GROUND_Y)
        self.player.reset()
        self.player.lives = 3
        self.camera_x = 0
        self.current_obstacle_index = 0
        self.hits_this_level = 0
        self.level_score = 0
        self.level_bonus = 0
        self.combo.active = False
        self.combo.result = None

        if self.level.has_countdown:
            # Calculate time based on distance and speed
            end_x = self.level.get_level_end_x()
            self.countdown_max = end_x / self.level.scroll_speed / FPS + 5
            self.countdown = self.countdown_max

        self.state = self.STATE_LEVEL_INTRO

    def run_frame(self):
        """Run a single frame. Called by async loop for web compatibility."""
        self.clock.tick(FPS)
        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        if self.state == self.STATE_TITLE:
            self._handle_title(events)
        elif self.state == self.STATE_LEVEL_INTRO:
            self._handle_level_intro(events)
        elif self.state == self.STATE_PLAYING:
            self._handle_playing(events)
        elif self.state == self.STATE_GAME_OVER:
            self._handle_game_over(events)
        elif self.state == self.STATE_LEVEL_COMPLETE:
            self._handle_level_complete(events)
        elif self.state == self.STATE_VICTORY:
            self._handle_victory(events)

        pygame.display.flip()

    def run(self):
        while True:
            self.run_frame()

    # === STATE HANDLERS ===

    def _handle_title(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.score = 0
                    self.start_level(1)
        self.ui.draw_title_screen(self.screen, self.highscore)

    def _handle_level_intro(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.state = self.STATE_PLAYING
        self.ui.draw_level_intro(
            self.screen,
            self.current_level_num,
            self.level.name,
            self.level.chapter,
            self.level.chapter_num
        )

    def _handle_playing(self, events):
        pressed = pygame.key.get_pressed()

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.state = self.STATE_TITLE
                    return

        # === UPDATE ===

        # Auto-scroll
        self.camera_x += self.level.scroll_speed

        # Player update
        self.player.update()

        # Combo update
        self.combo.update()

        # Countdown for final level
        if self.level.has_countdown:
            self.countdown -= 1.0 / FPS
            if self.countdown <= 0:
                self.player.lives = 0

        # Check for approaching obstacles — trigger combo
        if self.current_obstacle_index < len(self.level.obstacles):
            obs = self.level.obstacles[self.current_obstacle_index]
            screen_x = obs.x - self.camera_x

            # Trigger combo when obstacle approaches
            if not obs.combo_shown and screen_x < self.combo_trigger_distance + 100 and screen_x > 0:
                obs.combo_shown = True
                self.combo.generate(self.level.time_limit)

            # Check combo result
            if obs.combo_shown and not obs.combo_resolved:
                result = self.combo.check_input(pressed)
                if result == "success":
                    obs.combo_resolved = True
                    obs.active = False
                    self.level_score += 10
                    # Speed bonus
                    elapsed = time.time() - self.combo.start_time
                    if elapsed < 0.5:
                        self.level_score += 5
                    # Execute the action
                    if obs.action == "jump":
                        self.player.jump()
                    elif obs.action == "crouch":
                        self.player.crouch()
                        # Auto-uncrouch after a bit
                        pygame.time.set_timer(pygame.USEREVENT + 1, 500, True)
                    self.current_obstacle_index += 1
                elif result == "fail":
                    obs.combo_resolved = True
                    self.player.take_hit()
                    self.hits_this_level += 1
                    self.current_obstacle_index += 1

            # Collision check (if combo wasn't resolved and obstacle is at player)
            if obs.combo_shown and not obs.combo_resolved and screen_x < self.player.x:
                obs.combo_resolved = True
                self.combo.active = False
                self.combo.result = "fail"
                self.combo.result_timer = 40
                self.player.take_hit()
                self.hits_this_level += 1
                self.current_obstacle_index += 1

        # Handle uncrouch event
        for event in events:
            if event.type == pygame.USEREVENT + 1:
                self.player.uncrouch()

        # Check game over
        if self.player.lives <= 0:
            self.state = self.STATE_GAME_OVER
            return

        # Check level complete
        level_end = self.level.get_level_end_x()
        if self.camera_x >= level_end:
            # Calculate bonus
            perfect = (self.hits_this_level == 0)
            self.level_bonus = self.level_score if perfect else 0
            self.score += self.level_score + self.level_bonus

            if self.score > self.highscore:
                self.highscore = self.score
                self._save_highscore()

            if self.current_level_num >= Level.get_total_levels():
                self.state = self.STATE_VICTORY
            else:
                self.state = self.STATE_LEVEL_COMPLETE
            return

        # === DRAW ===
        self._draw_game()

    def _draw_game(self):
        # Background
        self.screen.fill(self.level.bg_color)

        # Stars (parallax)
        for sx, sy, size, brightness in self.stars:
            draw_x = (sx - self.camera_x * 0.2) % (WIDTH * 3)
            if 0 <= draw_x <= WIDTH:
                pygame.draw.circle(
                    self.screen,
                    (brightness, brightness, brightness),
                    (int(draw_x), sy), size
                )

        # Earth on horizon (chapter 1)
        if self.level.chapter_num == 1:
            earth_x = WIDTH - 100 - int(self.camera_x * 0.05) % 50
            pygame.draw.circle(self.screen, (40, 80, 150), (earth_x, 60), 30)
            pygame.draw.circle(self.screen, (30, 100, 50), (earth_x - 5, 55), 30)
            pygame.draw.circle(self.screen, (40, 80, 150), (earth_x, 60), 30, 1)

        # Neon lights for alien base
        if self.level.chapter_num >= 3:
            t = pygame.time.get_ticks() * 0.001
            for i in range(5):
                nx = (i * 200 - int(self.camera_x * 0.5)) % (WIDTH + 200) - 100
                glow_y = GROUND_Y - 100 + int(math.sin(t + i) * 10)
                color_cycle = [
                    (80, 0, 150), (150, 0, 80), (0, 100, 150),
                    (150, 80, 0), (0, 150, 100)
                ]
                c = color_cycle[i % len(color_cycle)]
                pygame.draw.circle(self.screen, c, (nx, glow_y), 4)

        # Ground
        pygame.draw.rect(
            self.screen, self.level.ground_color,
            (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y)
        )
        # Ground detail line
        pygame.draw.line(
            self.screen,
            tuple(min(c + 20, 255) for c in self.level.ground_color),
            (0, GROUND_Y), (WIDTH, GROUND_Y), 2
        )

        # Ground texture
        for i in range(0, WIDTH, 30):
            gx = (i + int(self.camera_x * 0.8)) % (WIDTH + 60) - 30
            pygame.draw.circle(
                self.screen,
                tuple(max(c - 10, 0) for c in self.level.ground_color),
                (gx, GROUND_Y + 15), 3
            )

        # Obstacles
        for obs in self.level.obstacles:
            screen_x = obs.x - self.camera_x
            if -100 < screen_x < WIDTH + 100:
                # Temporarily shift for drawing
                original_x = obs.x
                obs.x = screen_x
                obs.draw(self.screen)
                obs.x = original_x

                # Draw action hint icon above obstacle
                if obs.active and obs.combo_shown and not obs.combo_resolved:
                    hint_text = "JUMP" if obs.action == "jump" else "DUCK"
                    hint_font = pygame.font.Font(None, 20)
                    hint = hint_font.render(hint_text, True, (200, 200, 100))
                    self.screen.blit(hint, (screen_x + obs.width // 2 - hint.get_width() // 2, obs.y - 25))

        # Player
        self.player.draw(self.screen)

        # Combo display
        self.combo.draw(self.screen, WIDTH)

        # UI
        self.ui.draw_lives(self.screen, self.player.lives)
        self.ui.draw_score(self.screen, self.score + self.level_score)
        self.ui.draw_level_info(self.screen, self.current_level_num, self.level.name, self.level.chapter)

        # Level progress bar
        level_end = self.level.get_level_end_x()
        progress = self.camera_x / level_end if level_end > 0 else 0
        self.ui.draw_level_progress(self.screen, progress)

        # Countdown
        if self.level.has_countdown:
            self.ui.draw_countdown(self.screen, max(0, self.countdown), self.countdown_max)

    def _handle_game_over(self, events):
        self._draw_game()
        self.ui.draw_game_over(self.screen, self.score + self.level_score, self.current_level_num)

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.score = 0
                    self.start_level(self.current_level_num)
                elif event.key == pygame.K_ESCAPE:
                    self.state = self.STATE_TITLE

    def _handle_level_complete(self, events):
        self._draw_game()
        perfect = (self.hits_this_level == 0)
        self.ui.draw_level_complete(
            self.screen, self.current_level_num,
            self.score, self.level_bonus, perfect
        )

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.start_level(self.current_level_num + 1)

    def _handle_victory(self, events):
        self.ui.draw_victory(self.screen, self.score)

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    self.state = self.STATE_TITLE
