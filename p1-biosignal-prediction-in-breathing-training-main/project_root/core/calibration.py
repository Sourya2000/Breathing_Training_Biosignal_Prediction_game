import pygame
import time
import core.serial_reader as sr
from config import *
from utils.modify_serial_reader import modify_serial_reader


def calibrate_lung_function(screen, clock):
    font = pygame.font.SysFont('Arial', 28)
    start_time = time.time()
    samples = []

    while time.time() - start_time < CALIBRATION_TIME:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None

        if KEYBOARD_CONTROL:
            modify_serial_reader(sr)

        # print (f"Flow: {sr.flow_rate}")
        samples.append(abs(sr.flow_rate))

        screen.fill(BG_COLOR)
        msg = font.render("Breathe in and out deeply", True, TEXT_COLOR)
        screen.blit(msg, (SCREEN_WIDTH//2 - msg.get_width()//2, SCREEN_HEIGHT//2))
        pygame.display.flip()
        clock.tick(FPS)

    max_flow = max(samples) if samples else 1
    print("[Kalibrierung] Max Flow:", max_flow)

    # reference value of 3 l/s for now
    normal_value = 3.0
    if max_flow < normal_value * 0.6:
        return "leicht"
    elif max_flow < normal_value:
        return "mittel"
    else:
        return "schwer"
