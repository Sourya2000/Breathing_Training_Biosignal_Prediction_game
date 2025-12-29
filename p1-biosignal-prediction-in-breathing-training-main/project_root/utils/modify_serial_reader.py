import pygame


def modify_serial_reader(serial):
    keys = pygame.key.get_pressed()
    if keys[pygame.K_UP]:
        serial.flow_rate += 0.1
        serial.volume -= 5
    elif keys[pygame.K_DOWN]:
        serial.flow_rate -= 0.1
        serial.volume += 5