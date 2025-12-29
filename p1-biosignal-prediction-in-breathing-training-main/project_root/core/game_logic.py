import pygame
import random
from config import *



class Dragon(pygame.sprite.Sprite):
    """Not in use"""
    def __init__(self, image):
        super().__init__()
        self.image = pygame.transform.scale(image, (100, 60))
        self.rect = self.image.get_rect()
        self.rect.center = (100, SCREEN_HEIGHT // 2)
        self.velocity = 0

    def update(self, flow_rate, difficulty):
        gravity = 0.2
        sensitivity = 5.0

        if difficulty == "leicht":
            sensitivity = 8.0
        elif difficulty == "schwer":
            sensitivity = 3.5

        self.velocity += gravity
        self.velocity -= flow_rate / sensitivity
        self.rect.y += int(self.velocity)

        if self.rect.top < 0:
            self.rect.top = 0
            self.velocity = 0
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
            self.velocity = 0

class Obstacle(pygame.sprite.Sprite):
    """Not in use"""
    def __init__(self, x):
        super().__init__()
        self.image = pygame.Surface((40, random.randint(100, 300)))
        self.image.fill((0, 150, 0))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = random.choice([0, SCREEN_HEIGHT - self.rect.height])
        self.speed = 5

    def update(self):
        self.rect.x -= self.speed
        if self.rect.right < 0:
            self.kill()


class User:
    def __init__(self, *args, **kwargs):
        if len(args) == 1 and isinstance(args[0], (list, tuple)) and len(args[0]) >= 7:
            self.id, self.first_name, self.last_name, self.date_of_birth, self.gender, self.height, self.username = args[0][:7]
        elif len(args) == 7:
            self.id, self.first_name, self.last_name, self.date_of_birth, self.gender, self.height, self.username = args
        elif all(k in kwargs for k in ("id", "first_name", "last_name", "date_of_birth", "gender", "height", "username")):
            self.id = kwargs["id"]
            self.first_name = kwargs["first_name"]
            self.last_name = kwargs["last_name"]
            self.date_of_birth = kwargs["date_of_birth"]
            self.gender = kwargs["gender"]
            self.height = kwargs["height"]
            self.username = kwargs["username"]
        else:
            raise ValueError("Invalid arguments")

    def __repr__(self):
        return f"User(id={self.id}, first_name={self.first_name}, last_name={self.last_name}, date_of_birth={self.date_of_birth}, gender={self.gender}, height={self.height}, username={self.username})"

class Player(pygame.sprite.Sprite):
    """Not in use"""
    MAX_LIVES = 3

    def __init__(self, platform_rect):
        super().__init__()
        self.image = pygame.Surface((40, 60))
        self.image.fill((0, 0, 200))
        self.rect = self.image.get_rect(midbottom=(platform_rect.centerx, platform_rect.top))
        self.velocity_y = 0
        self.velocity_x = 0
        self.on_ground = True
        self.lives = Player.MAX_LIVES
        self.apex_reached = False
        self.feasible_jump = False
        self.prev_bottom = self.rect.bottom
        self.last_direction = "down"

    def jump(self, strength, required_height, target_x):
        max_velocity_y = int((2 * GRAVITY * MAX_JUMP_HEIGHT) ** 0.5)
        self.velocity_y = -min(strength, max_velocity_y)
        self.velocity_x = 0
        self.on_ground = False
        self.apex_reached = False
        self.feasible_jump = strength * strength / (2 * GRAVITY) >= required_height
        self.target_x = target_x

    def update(self, target_platform, screen):
        self.rect.y += self.velocity_y
        self.rect.x += self.velocity_x

        if not self.apex_reached and self.velocity_y >= 0:
            self.apex_reached = True
            if self.feasible_jump:
                fall_distance = abs(self.rect.centery - target_platform.rect.centery)
                time_to_fall = (2 * fall_distance / GRAVITY) ** 0.5
                dx = self.target_x - self.rect.centerx
                self.velocity_x = dx / max(time_to_fall, 1)

        self.rect.centerx = max(20, min(screen.get_width() - 20, self.rect.centerx))
        current_direction = "down" if self.velocity_y >= 0 else "up"
        if current_direction != self.last_direction:
            self.last_direction = current_direction

class Platform(pygame.sprite.Sprite):
    """Not in use"""
    def __init__(self, x, y, width=200, height=20):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.image.fill((0, 200, 0))
        self.rect = self.image.get_rect(center=(x, y))

class FlowSimulator:
    """Not in use"""
    def __init__(self):
        self.flow_data = []
        self.start_time = None

    def start_exhale(self):
        self.flow_data = []
        self.start_time = pygame.time.get_ticks()

    def record_sample(self):
        flow = random.randint(10, 60)
        self.flow_data.append(flow)

    def get_fev1(self):
        return sum(self.flow_data) * (FLOW_SAMPLE_INTERVAL / 1000.0)