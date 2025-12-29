import pygame
import time
from config import *
import copy
from datetime import datetime

import core.serial_reader as sr
from core.renderer_logic import Renderer
from core.game_state import GameState
from collections import deque
from core.log import Log
from core.Metrics_calculation import show_statistics


def show_message_and_wait(screen, message, duration=5):
    """Display a message on the screen for a specified duration."""
    background = screen.copy()
    font = pygame.font.SysFont(None, 72)
    text_surface = font.render(message, True, (255, 255, 255))
    text_rect = text_surface.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2))
    start_time = time.time()
    while time.time() - start_time < duration:

        screen.blit(background, (0, 0))
        screen.blit(text_surface, text_rect)

        pygame.display.flip()
        clock.tick(FPS)

def start_game(screen, profile, calibration_data, initial_state):
    """Main game loop handling events such as reset and stop button, rendering login in the screen
    , and state updates. This also saves the session data to a file upon game completion or exit."""
    pygame.init()
    pygame.display.set_caption("Breathing Trainer with Baseline Offset")
    clock = pygame.time.Clock()
    renderer = Renderer(screen, calibration_data)

    game_state = initial_state.copy()

    sr.start_serial_thread()

    stop_button_rect = None  # track it each frame
    reset_button_rect = None 
    running = True
    while running:
        save_log = False
        # --- events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                renderer.screen = screen
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if stop_button_rect and stop_button_rect.collidepoint(event.pos):
                    running = False  # cleanly end game loop
                    save_log=True
                elif reset_button_rect and reset_button_rect.collidepoint(event.pos):
                    game_state = copy.deepcopy(initial_state)
                    game_state['start_time'] = time.time()
                    renderer.__init__(renderer.screen, renderer.calibration_data)  # reset renderer
                    save_log=True

        path_points = renderer.draw_path_and_spawn_coins(game_state)
        # if(game_state['tracking_state'] == TrackingState['TRACKING_ACTIVE']):
        #     renderer.update_coins(game_state)
        # else:
        #     renderer.last_phase_at_edge = None

        GameState.coin(game_state, renderer)
        GameState.update(game_state, sr)
        stop_button_rect, reset_button_rect = renderer.draw_all(game_state, path_points)

        # --- check conditions ---
        if game_state['lives'] <= 0:
            show_message_and_wait(screen, "Restarting the Game again", 5) 
            #retain the flow values even if user loses all lives
            temp_flow = game_state['flow_values']
            game_state = copy.deepcopy(initial_state)
            game_state['flow_values'] = temp_flow
            game_state['start_time'] = time.time()
            renderer.__init__(renderer.screen, renderer.calibration_data)
            continue  # skip rest of loop this frame

        if game_state['score'] >= SCORE_TO_COMPLETE_GAME:
            show_message_and_wait(screen, "Congratulations! You completed the game!", 10)
            running = False
            save_log = True

        if not TESTING:
            if(game_state['tracking_state'] ==TrackingState['TRACKING_ACTIVE']):
                game_state['flow_values'].append(str(sr.flow_rate)+"\r\n")

            if save_log:
                # Save session data to a file
                Log.save_log(profile.username, game_state['flow_values'])

        # pygame.display.flip()
        clock.tick(FPS)
    return
    # pygame.quit()