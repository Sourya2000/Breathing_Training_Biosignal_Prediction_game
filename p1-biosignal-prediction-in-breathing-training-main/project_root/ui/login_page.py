import pygame
import sys
import time
import os
from ui.widgets import Button, TextInput
from config import *
from utils.data_base import UserDatabase
from core.game_logic import User

pygame.init()

# Display
screen = pygame.display.set_mode((1000, 600), pygame.RESIZABLE)
pygame.display.set_caption("Login Page")

# Load right-hand side background image
background_img = pygame.image.load("project_root/assets/images/login_bg.jpg")

# ---- Input Fields and Buttons ----
email_input = TextInput("Username")
password_input = TextInput("Password", password=True)
signup_button = Button("Sign Up", (0, 0), FONT_SMALL, LIGHT_BLUE, BLUE_HOVER)
login_button = Button("Login", (0, 0), FONT_MEDIUM, WHITE, WHITE, bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True)

# Feedback
feedback_message = ""
feedback_color = RED

# ---- Utility Functions ----
def draw_text_centered(surface, text, font, color, center):
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=center)
    surface.blit(rendered, rect)

def draw_right_image(surface, width, height):
    img_area = pygame.Rect(width // 2, 0, width // 2, height)
    img_scaled = pygame.transform.scale(background_img, (img_area.width, img_area.height))
    surface.blit(img_scaled, img_area)

def draw_login_form(surface, width, height):
    global feedback_message, feedback_color

    form_width = int(width * 0.5)
    margin_x = int(form_width * 0.1)
    y = lambda r: int(height * r)

    # Title
    draw_text_centered(surface, "Login", FONT_BIG, BLACK, (form_width // 2, y(0.15)))

    # Email input
    email_rect = pygame.Rect(margin_x, y(0.22), form_width - 2 * margin_x, 30)
    email_input.draw(surface, email_rect, FONT_SMALL)

    # Password input
    password_rect = pygame.Rect(margin_x, y(0.32), form_width - 2 * margin_x, 30)
    password_input.draw(surface, password_rect, FONT_SMALL)

    # Feedback message
    if feedback_message:
        draw_text_centered(surface, feedback_message, FONT_SMALL, feedback_color, (form_width // 2, y(0.40)))

    # Login button
    login_button.center = (form_width // 2, y(0.47))
    login_button.draw(surface)

    # Sign up
    draw_text_centered(surface, "Don't have an account?", FONT_SMALL, BLACK, (form_width // 2 - 50, y(0.60)))
    signup_button.center = (form_width // 2 + 80, y(0.60))
    signup_button.draw(surface)

    return email_rect, password_rect

# ---- Simple Validation ----
def validate_login(username, password):
    db = UserDatabase()
    user = db.login_user(username, password)
    db.close()
    if user:
        print("Login successful:", user)
        return user
    else:
        print("Invalid credentials")
        return None

# ---- Main Loop ----
def login_page():
    global screen, feedback_message, feedback_color
    while True:
        screen.fill(WHITE)
        width, height = screen.get_size()
        mouse_pos = pygame.mouse.get_pos()

        email_rect, password_rect = draw_login_form(screen, width, height)
        draw_right_image(screen, width, height)

        signup_button.update_hover(mouse_pos)
        login_button.update_hover(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)

            else:
                email_input.handle_event(event)
                password_input.handle_event(event)

                if signup_button.is_clicked(event):
                    print("Sign Up clicked!")
                    from ui.signup_page import signup_page
                    signup_page(screen)

                if login_button.is_clicked(event):
                    user = validate_login(email_input.text, password_input.text)
                    if user:
                        from ui.landing_page import landing_page
                        landing_page(User(user))
                    else:
                        feedback_message = "Invalid username or password"
                        feedback_color = RED

        email_input.update()
        password_input.update()

        pygame.display.flip()
        clock.tick(60)
