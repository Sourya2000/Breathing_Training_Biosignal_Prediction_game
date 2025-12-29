# file: ui/landing_page.py   (or wherever your landing_page() lives)

import pygame
import json
import os
from core.calculate_gli_scores import get_gli_scores
from ui.widgets import Button, TextInput
from config import *
from core.game_logic import User
from ui.calibration_game import calibration_game
from utils.game_progression import user_progression
from core.Metrics_calculation import show_statistics
import core.serial_reader as sr

# NEW: use tkinter for the OS file dialog
import tkinter as tk
from tkinter import filedialog

import time
from collections import deque

pygame.init()
FONT = pygame.font.SysFont('Arial', 24)
screen = pygame.display.set_mode((800, 600), pygame.RESIZABLE)
playful_font = pygame.font.Font("project_root/assets/fonts/LuckiestGuy-Regular.ttf", 60)
background_img = pygame.image.load("project_root/assets/images/landing_background_3.jpg")
no_callibration_background_img = pygame.image.load("project_root/assets/images/callibrarate_first_bg.png")


def render_playful_caption(text, font, main_color, shadow_color, offset=(4, 4)):
    text_surface = font.render(text, True, main_color)
    shadow_surface = font.render(text, True, shadow_color)
    width = text_surface.get_width() + offset[0]
    height = text_surface.get_height() + offset[1]
    result = pygame.Surface((width, height), pygame.SRCALPHA)
    result.blit(shadow_surface, offset)
    result.blit(text_surface, (0, 0))
    return result

def create_glass_panel(size, radius=25, color=(255, 255, 255), alpha=60,
                       shadow_offset=(5, 5), shadow_alpha=70,
                       border_color=(255, 255, 255), border_alpha=100, border_width=2):
    width, height = size
    panel_surface = pygame.Surface((width, height), pygame.SRCALPHA)
    shadow_surface = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(shadow_surface, (0, 0, 0, shadow_alpha), shadow_surface.get_rect(), border_radius=radius)
    pygame.draw.rect(panel_surface, (*color, alpha), panel_surface.get_rect(), border_radius=radius)
    pygame.draw.rect(panel_surface, (*border_color, border_alpha), panel_surface.get_rect(),
                     width=border_width, border_radius=radius)
    return panel_surface, shadow_surface, shadow_offset

def _open_file_dialog():
    # Run a hidden Tk root just to show the OS file picker
    root = tk.Tk()
    root.withdraw()
    root.update()
    path = filedialog.askopenfilename(
        title="Select archived flow file",
        filetypes=[("Text/CSV files", "*.txt *.csv *.dat *.log"), ("All files", "*.*")]
    )
    root.destroy()
    return path

def show_calibration_warning(clock, heading_message, line_message):
    global screen  # so VIDEORESIZE keeps working

    # UI sizes
    panel_w, panel_h = 720, 260
    go_back_btn = Button(
        "Go Back", (0, 0), FONT, WHITE, WHITE,
        bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True,
        width=200, height=60
    )
    small_font = pygame.font.SysFont("Arial", 22)

    showing = True
    while showing:
        w, h = screen.get_size()

        # Background stays visible
        screen.blit(pygame.transform.scale(no_callibration_background_img, (w, h)), (0, 0))

        # Dimmer overlay
        dimmer = pygame.Surface((w, h), pygame.SRCALPHA)
        dimmer.fill((0, 0, 0, 120))
        screen.blit(dimmer, (0, 0))

        # Centered glass panel
        px, py = (w - panel_w) // 2, (h - panel_h) // 2
        panel_surf, shadow_surf, off = create_glass_panel((panel_w, panel_h))
        screen.blit(shadow_surf, (px + off[0], py + off[1]))
        screen.blit(panel_surf, (px, py))

        # Title + message
        title = render_playful_caption(heading_message, playful_font,
                                      (255, 230, 120), (120, 70, 0))
        screen.blit(title, (w // 2 - title.get_width() // 2, py + 24))

        lines = line_message
        for i, line in enumerate(lines):
            txt = small_font.render(line, True, WHITE)
            screen.blit(txt, (w // 2 - txt.get_width() // 2, py + 110 + i * 28))

        # Button
        go_back_btn.center = (w // 2, py + panel_h - 45)
        go_back_btn.update_hover(pygame.mouse.get_pos())
        go_back_btn.draw(screen)

        pygame.display.flip()

        # Events
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                return  # exit whole page
            elif e.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((e.w, e.h), pygame.RESIZABLE)
            elif e.type == pygame.MOUSEBUTTONDOWN and go_back_btn.is_clicked(e):
                showing = False

        clock.tick(60)


def landing_page(user: User):
    running = True
    clock = pygame.time.Clock()
    calibration_data = None
    if TESTING:
        calibration_data =  {'peak': {'mean_frequency': 0.39285714285714285, 'mean_peak_height': 0.3845070024502812, 'n_peaks': 14}}

    global screen

    BTN_WIDTH, BTN_HEIGHT = 180, 50
    BTN_SPACING = 20
    PANEL_PADDING = 20
    NUM_PANEL_BTNS = 4

    panel_width = BTN_WIDTH + 2 * PANEL_PADDING
    panel_height = NUM_PANEL_BTNS * BTN_HEIGHT + (NUM_PANEL_BTNS + 1) * BTN_SPACING

    start_game_btn = Button("Start Game", (0, 0), FONT, WHITE, WHITE,
                            bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True,
                            width=BTN_WIDTH, height=BTN_HEIGHT)
    archive_btn = Button("Archive", (0, 0), FONT, WHITE, WHITE,
                         bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True,
                         width=BTN_WIDTH, height=BTN_HEIGHT)

    calibration_game_btn = Button("Calibration", (0, 0), FONT, WHITE, WHITE,
                        bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True,
                        width=BTN_WIDTH, height=BTN_HEIGHT)
    user_history_btn = Button("User History", (0, 0), FONT, WHITE, WHITE,
                              bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True,
                              width=BTN_WIDTH, height=BTN_HEIGHT)

    settings_btn = Button("", (200, 200), None, None, None,
                          width=40, height=40, image_path="project_root/assets/images/icon_settings.png")

    buttons_in_panel = [calibration_game_btn, start_game_btn, archive_btn, user_history_btn]

    while running:
        width, height = screen.get_size()
        screen.blit(pygame.transform.scale(background_img, (width, height)), (0, 0))

        caption = render_playful_caption("AMS Breathing Trainer", playful_font, (90, 220, 90), (0, 40, 0))
        screen.blit(caption, (width // 2 - caption.get_width() // 2, int(height * 0.05)))

        panel_x = width - panel_width - 40
        panel_y = height - panel_height - 40
        panel_surface, shadow_surface, offset = create_glass_panel((panel_width, panel_height))
        screen.blit(shadow_surface, (panel_x + offset[0], panel_y + offset[1]))
        screen.blit(panel_surface, (panel_x, panel_y))

        for idx, button in enumerate(buttons_in_panel):
            center_x = panel_x + panel_width // 2
            center_y = panel_y + BTN_SPACING * (idx + 1) + BTN_HEIGHT * idx + BTN_HEIGHT // 2
            button.center = (center_x, center_y)

        settings_btn.center = (width - 50, 40)

        mouse_pos = pygame.mouse.get_pos()
        for btn in buttons_in_panel + [settings_btn]:
            btn.update_hover(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if start_game_btn.is_clicked(event):

                    if calibration_data is None and NEED_CALIBRATION:
                        lines = [
                            "You can't fly yet - Calibrate before flying."
                        ]
                        show_calibration_warning(clock, "Callibration Required", lines)
                    else:
                        import core.game

                        target_volume = user_progression(user, calibration_data["peak"]["mean_peak_height"])
                        calibration_data["peak"]["mean_peak_height"] = target_volume
                        if VERBOSE:
                            print(calibration_data)

                        initial_state = {
                            'tracking_state': TrackingState['TRAINING_PHASE'] if not TESTING else TrackingState['TRACKING_ACTIVE'],
                            'inhale_started': False,
                            'previous_flow': 0.0,
                            'volume': 0.0,
                            'accumulator': 0.0,
                            'start_time': time.time(),
                            'ball_radius': 20,
                            "sample_counter":0,
                            'score': 0,
                            'lives': 5,
                            'coins': [],
                            'flow_values': [],
                            'flow_history': deque(maxlen=12),
                            "training_lives": 0,

                        }
                        core.game.start_game(screen, user, calibration_data, initial_state)

                elif archive_btn.is_clicked(event):
                    path = _open_file_dialog()
                    if path:
                        from ui.interactive_graph_view import run_graph_view
                        run_graph_view(path, on_back=lambda: None)
                elif settings_btn.is_clicked(event):
                    from ui.settings_page import settings_page
                    settings_page(user, screen)
                elif calibration_game_btn.is_clicked(event):
                    if sr.selected_baud_rate is None:
                        # Show serial port not connected
                        lines = [
                            "You can't fly yet - Check for serial messages first."
                        ]
                        show_calibration_warning(clock, "Check serial settings", lines)
                        continue
                    calibration_data = None
                    calibration_data = calibration_game(user, screen, clock)

                    gli_tv = get_gli_scores(user.date_of_birth, user.gender, user.height)["tv"]
                    if TESTING:
                        calibration_data =  {'peak': {'mean_frequency': 0.39285714285714285, 'mean_peak_height': 0.3845070024502812, 'n_peaks': 14}}
                    print("Calibration Data:", calibration_data) if calibration_data else None
                elif user_history_btn.is_clicked(event):
                    show_statistics(screen, user)

        for btn in buttons_in_panel + [settings_btn]:
            btn.draw(screen)

        pygame.display.flip()
        clock.tick(60)
    return
    # pygame.quit()
