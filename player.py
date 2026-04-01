import pygame


class Player:
    WIDTH = 40
    HEIGHT = 50
    COLOR = (220, 220, 240)
    GRAVITY = 0.8
    JUMP_FORCE = -14
    CROUCH_HEIGHT = 25

    def __init__(self, x, y_ground):
        self.x = x
        self.y_ground = y_ground
        self.y = y_ground
        self.vel_y = 0
        self.on_ground = True
        self.crouching = False
        self.lives = 3
        self.invincible_timer = 0  # frames of invincibility after hit
        self.current_height = self.HEIGHT

        # Animation
        self.frame = 0
        self.frame_timer = 0
        self.hit_flash = 0

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y - self.current_height, self.WIDTH, self.current_height)

    def jump(self):
        if self.on_ground:
            self.vel_y = self.JUMP_FORCE
            self.on_ground = False
            self.crouching = False

    def crouch(self):
        if self.on_ground:
            self.crouching = True
            self.current_height = self.CROUCH_HEIGHT

    def uncrouch(self):
        self.crouching = False
        self.current_height = self.HEIGHT

    def take_hit(self):
        if self.invincible_timer > 0:
            return False
        self.lives -= 1
        self.invincible_timer = 90  # 1.5 seconds at 60fps
        self.hit_flash = 30
        return True

    def update(self):
        # Gravity
        if not self.on_ground:
            self.vel_y += self.GRAVITY
            self.y += self.vel_y
            if self.y >= self.y_ground:
                self.y = self.y_ground
                self.vel_y = 0
                self.on_ground = True

        # Timers
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        if self.hit_flash > 0:
            self.hit_flash -= 1

        # Animation
        self.frame_timer += 1
        if self.frame_timer >= 8:
            self.frame_timer = 0
            self.frame = (self.frame + 1) % 4

    def draw(self, surface):
        # Blink when invincible
        if self.invincible_timer > 0 and self.invincible_timer % 6 < 3:
            return

        color = (255, 80, 80) if self.hit_flash > 0 else self.COLOR
        r = self.rect

        # Body
        pygame.draw.rect(surface, color, r)

        # Helmet visor
        visor_y = r.top + 5
        visor_rect = pygame.Rect(r.x + 8, visor_y, 24, 14)
        pygame.draw.rect(surface, (100, 180, 255), visor_rect)
        pygame.draw.rect(surface, (60, 120, 200), visor_rect, 1)

        # Legs animation (running)
        if self.on_ground and not self.crouching:
            leg_offsets = [(5, 0), (5, 3), (5, 0), (5, -3)]
            off = leg_offsets[self.frame]
            pygame.draw.rect(surface, color, (r.x + 5, r.bottom, 10, 8 + off[1]))
            pygame.draw.rect(surface, color, (r.x + 25, r.bottom, 10, 8 - off[1]))
        elif not self.on_ground:
            # Tucked legs in air
            pygame.draw.rect(surface, color, (r.x + 5, r.bottom, 12, 5))
            pygame.draw.rect(surface, color, (r.x + 23, r.bottom, 12, 5))

    def reset(self):
        self.y = self.y_ground
        self.vel_y = 0
        self.on_ground = True
        self.crouching = False
        self.current_height = self.HEIGHT
        self.invincible_timer = 0
        self.hit_flash = 0
        self.lives = 3
