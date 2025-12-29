import pygame
import sys
import time
import os
from ui.widgets import Button, TextInput, Checkbox
from config import *
from utils.data_base import UserDatabase
from datetime import datetime
import config

pygame.init()

# Display
pygame.display.set_caption("Sign Up Page")

# Load background image for left-hand side
background_img = pygame.image.load("project_root/assets/images/login_bg.jpg")



# ---- TextInput Fields ----
first_name_input = TextInput("First Name")
last_name_input = TextInput("Last Name")
day_input = TextInput("DD")
month_input = TextInput("MM")
year_input = TextInput("YYYY")
height_input = TextInput("Height (cm)")
username_input = TextInput("Username")
password_input = TextInput("Password", password=True)

male_checkbox = Checkbox("Male", checked=True)
female_checkbox = Checkbox("Female")

# ---- Buttons ----
submit_button = Button("Create Account", (0, 0), FONT_MEDIUM, WHITE, WHITE, bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True)
login_nav_button = Button("Log In", (0, 0), FONT_SMALL, LIGHT_BLUE, BLUE_HOVER)

# Feedback message
feedback_message = ""
feedback_color = RED

# ---- Utility Functions ----
def draw_text_centered(surface, text, font, color, center):
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=center)
    surface.blit(rendered, rect)

def draw_left_image(surface, width, height):
    img_area = pygame.Rect(0, 0, width // 2, height)
    img_scaled = pygame.transform.scale(background_img, (img_area.width, img_area.height))
    surface.blit(img_scaled, img_area)

def draw_signup_form(surface, width, height):
    form_width = int(width * 0.5)
    x_offset = width // 2
    margin_x = int(form_width * 0.1)
    y = lambda r: int(height * r)

    draw_text_centered(surface, "Sign Up", FONT_BIG, BLACK, (x_offset + form_width // 2, y(0.08)))

    fields = [
        (first_name_input, 0.18),
        (last_name_input, 0.26),
        (height_input, 0.50),
        (username_input, 0.58),
        (password_input, 0.66),
    ]

    for input_field, y_ratio in fields:
        rect = pygame.Rect(x_offset + margin_x, y(y_ratio), form_width - 2 * margin_x, 30)
        input_field.draw(surface, rect, FONT_SMALL)

    # Date of Birth Section (Day, Month, Year on same line)
    dob_y = y(0.34)
    dob_width = (form_width - 2 * margin_x - 20) // 3
    day_rect = pygame.Rect(x_offset + margin_x, dob_y, dob_width, 30)
    month_rect = pygame.Rect(day_rect.right + 10, dob_y, dob_width, 30)
    year_rect = pygame.Rect(month_rect.right + 10, dob_y, dob_width, 30)

    day_input.draw(surface, day_rect, FONT_SMALL)
    month_input.draw(surface, month_rect, FONT_SMALL)
    year_input.draw(surface, year_rect, FONT_SMALL)

    # Gender Checkboxes
    gender_y = y(0.42)
    male_checkbox.draw(surface, (x_offset + margin_x, gender_y))
    female_checkbox.draw(surface, (x_offset + margin_x + 100, gender_y))

    submit_button.center = (x_offset + form_width // 2, y(0.78))
    submit_button.draw(surface)

    # Feedback
    if feedback_message:
        draw_text_centered(surface, feedback_message, FONT_SMALL, feedback_color, (x_offset + form_width // 2, y(0.73)))

    # Navigation link
    draw_text_centered(surface, "Have an account?", FONT_SMALL, BLACK, (x_offset + form_width // 2 - 50, y(0.87)))
    login_nav_button.center = (x_offset + form_width // 2 + 60, y(0.87))
    login_nav_button.draw(surface)

# ---- Main Loop ----
def signup_page(screen):
    global feedback_message, feedback_color
    while True:
        screen.fill(WHITE)
        width, height = screen.get_size()
        mouse_pos = pygame.mouse.get_pos()

        draw_left_image(screen, width, height)
        draw_signup_form(screen, width, height)

        submit_button.update_hover(mouse_pos)
        login_nav_button.update_hover(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)

            else:
                for input_field in [first_name_input, last_name_input, day_input, month_input, year_input, height_input, username_input, password_input]:
                    input_field.handle_event(event)

                if male_checkbox.handle_event(event):
                    male_checkbox.checked = True
                    female_checkbox.checked = False
                if female_checkbox.handle_event(event):
                    female_checkbox.checked = True
                    male_checkbox.checked = False

                if submit_button.is_clicked(event):
                    try:
                        dob = f"{year_input.text.zfill(4)}-{month_input.text.zfill(2)}-{day_input.text.zfill(2)}"
                        datetime.strptime(dob, "%Y-%m-%d")
                        height_val = float(height_input.text.replace (",", "."))
                        gender = "Male" if male_checkbox.checked else "Female"

                        db = UserDatabase()
                        success, message = db.register_user(
                            first_name=first_name_input.text,
                            last_name=last_name_input.text,
                            date_of_birth=dob,
                            gender=gender,
                            height=height_val,
                            username=username_input.text,
                            password=password_input.text
                        )
                        db.close()

                        feedback_message = message
                        feedback_color = GREEN if success else RED

                        if success:
                            from ui.login_page import login_page
                            login_page()
                    except ValueError as ve:
                        
                        feedback_message = "Invalid input: probably check date or height"
                        feedback_color = RED

                if login_nav_button.is_clicked(event):
                    print("Navigate to Login Page")
                    from ui.login_page import login_page
                    login_page()

        for input_field in [first_name_input, last_name_input, day_input, month_input, year_input, height_input, username_input, password_input]:
            input_field.update()

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()
