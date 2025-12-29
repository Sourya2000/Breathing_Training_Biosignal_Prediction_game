import os
import json
import pygame
from config import SESSION_DIR, SCREEN_WIDTH, SCREEN_HEIGHT, BG_COLOR
from utils.data_analysis import render_plot_to_surface

def view_history(profile):
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("show history")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('Arial', 28)

    # initialisation

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # do something

    pygame.quit()
