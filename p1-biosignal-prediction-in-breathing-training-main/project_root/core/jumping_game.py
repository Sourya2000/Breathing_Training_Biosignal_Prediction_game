import pygame
import sys
import random
import time
from config import *
from core.calibration import calibrate_lung_function
import core.serial_reader as sr
from ui.widgets import Button
from core.game_logic import Platform, Player, FlowSimulator


FPS = 60
MAX_LIVES = 3



def start_game(profile=None):
    pygame.init()
    screen = pygame.display.set_mode((800, 600), pygame.RESIZABLE)
    pygame.display.set_caption("Breathing Jump Game")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 36)

    

    def draw_hearts():
        for i in range(player.lives):
            pygame.draw.circle(screen, RED, (30 + i * 30, 30), 10)

    def update_camera():
        desired_y = screen.get_height() * 0.65
        offset = desired_y - player.rect.centery
        for plat in platforms:
            plat.rect.y += offset
        player.rect.y += offset

    
    sampling = False
    sample_timer = 0
    jump_required_volume = 1.0
    level = 1

    platforms = pygame.sprite.Group()
    base_platform = Platform(screen.get_width() // 2, screen.get_height() - 50)
    platforms.add(base_platform)
    current_platform = base_platform
    player = Player(current_platform.rect)
    player_group = pygame.sprite.GroupSingle(player)

    next_platform_y = current_platform.rect.y - 150
    global target_platform
    target_platform = Platform(random.randint(150, screen.get_width() - 150), next_platform_y)
    platforms.add(target_platform)
    flow_sim = FlowSimulator ()

    sr.start_serial_thread()
    volume = 0
    #while True:

    #    flow_rate = sr.flow_rate
    #    print ("Volume:")

        

    running = True
    while running:
        screen.fill(WHITE)
        dt = clock.tick(FPS)
        keys = pygame.key.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        if keys[pygame.K_SPACE] and player.on_ground:
            if not sampling:
                sampling = True
                flow_sim.start_exhale()
                sample_timer = 0

            sample_timer += dt
            if sample_timer >= FLOW_SAMPLE_INTERVAL:
                flow_sim.record_sample()
                sample_timer = 0

        elif sampling:
            sampling = False
            fev1 = flow_sim.get_fev1()
            jump_strength = int(fev1 * 5)
            platform_gap = abs(current_platform.rect.y - target_platform.rect.y)
            estimated_jump_height = (jump_strength ** 2) / (2 * GRAVITY)

            if fev1 >= jump_required_volume and estimated_jump_height >= platform_gap:
                player.jump(jump_strength, platform_gap, target_platform.rect.centerx)
            else:
                player.jump(jump_strength, platform_gap, current_platform.rect.centerx)
                player.lives -= 1
                if player.lives <= 0:
                    print("Game Over!")
                    running = False

        player.prev_bottom = player.rect.bottom
        player.update(target_platform, screen)

        if player.velocity_y > 0:
            if (player.rect.colliderect(target_platform.rect) and
                player.prev_bottom <= target_platform.rect.top + 5 and
                player.rect.bottom >= target_platform.rect.top):
                player.rect.bottom = target_platform.rect.top
                player.velocity_y = 0
                player.velocity_x = 0
                player.on_ground = True

                platforms.remove(current_platform)
                current_platform = target_platform
                level += 1
                jump_required_volume += 0.5
                new_gap = 150 + level * 10
                new_y = current_platform.rect.y - new_gap
                global MAX_JUMP_HEIGHT
                MAX_JUMP_HEIGHT = new_gap * 2
                target_platform = Platform(random.randint(150, screen.get_width() - 150), new_y)
                platforms.add(target_platform)

            elif (player.rect.colliderect(current_platform.rect) and
                  player.prev_bottom <= current_platform.rect.top + 5 and
                  player.rect.bottom >= current_platform.rect.top):
                player.rect.bottom = current_platform.rect.top
                player.velocity_y = 0
                player.velocity_x = 0
                player.on_ground = True
                if player.feasible_jump:
                    player.lives -= 1
                    if player.lives <= 0:
                        print("Game Over!")
                        running = False

        if not player.on_ground:
            player.velocity_y += GRAVITY

        update_camera()

        platforms.draw(screen)
        player_group.draw(screen)
        draw_hearts()
        level_text = font.render(f"Level: {level}", True, BLACK)
        screen.blit(level_text, (screen.get_width() - 150, 30))
        pygame.display.flip()

    pygame.quit()
