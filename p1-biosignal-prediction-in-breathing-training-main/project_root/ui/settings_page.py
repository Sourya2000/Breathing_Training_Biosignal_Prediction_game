import pygame
import sys
import time
from ui.widgets import Button, TextInput, Checkbox
from config import *
from utils.data_base import UserDatabase
from core.game_logic import User
from ui.serial_settings_page import *

from datetime import datetime

pygame.init()
pygame.display.set_caption("Settings")

clock = pygame.time.Clock()

first_name_input = None
last_name_input = None
day_input = None
month_input = None
year_input = None
height_input = None
username_input = None
password_input = None
#old_password_input = None
#new_password_input = None
male_checkbox = None
female_checkbox = None

save_button = Button("Save Changes", (0, 0), FONT_MEDIUM, WHITE, WHITE, bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True)
back_button = Button("Back", (0, 0), FONT_SMALL, LIGHT_BLUE, BLUE_HOVER)
nav_buttons = [
    Button("Profile", (0, 0), FONT_SMALL, BLACK, DARK_BLUE),
    Button("Serial", (0, 0), FONT_SMALL, BLACK, DARK_BLUE),
    Button("Back to Home", (0, 0), FONT_SMALL, BLACK, DARK_BLUE),
    Button("Logout", (0, 0), FONT_SMALL, BLACK, DARK_BLUE)    
]

feedback_message = ""
feedback_color = RED

current_section = 0

# ---- Utility Functions ----
def draw_text_centered(surface, text, font, color, center):
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=center)
    surface.blit(rendered, rect)

def draw_nav_bar(surface, width):
    bar_height = 50
    for i, btn in enumerate(nav_buttons):
        btn.center = (100 + i * 180, bar_height // 2)
        btn.draw(surface)

def draw_profile_section(surface, width, height):
    global feedback_message
    form_width = int(width * 0.6)
    x_offset = (width - form_width) // 2
    margin_x = int(form_width * 0.1)
    y = lambda r: int(height * r)

    draw_text_centered(surface, "Edit Profile", FONT_BIG, BLACK, (width // 2, y(0.12)))

    fields = [
        (first_name_input, 0.20),
        (last_name_input, 0.28),
        (height_input, 0.52),
        (username_input, 0.60),
        (password_input, 0.68),
        #(old_password_input, 0.68),
        #(new_password_input, 0.76),
    ]

    for input_field, y_ratio in fields:
        rect = pygame.Rect(x_offset + margin_x, y(y_ratio), form_width - 2 * margin_x, 30)
        input_field.draw(surface, rect, FONT_SMALL)

    dob_y = y(0.36)
    dob_width = (form_width - 2 * margin_x - 20) // 3
    day_rect = pygame.Rect(x_offset + margin_x, dob_y, dob_width, 30)
    month_rect = pygame.Rect(day_rect.right + 10, dob_y, dob_width, 30)
    year_rect = pygame.Rect(month_rect.right + 10, dob_y, dob_width, 30)

    day_input.draw(surface, day_rect, FONT_SMALL)
    month_input.draw(surface, month_rect, FONT_SMALL)
    year_input.draw(surface, year_rect, FONT_SMALL)

    gender_y = y(0.44)
    male_checkbox.draw(surface, (x_offset + margin_x, gender_y))
    female_checkbox.draw(surface, (x_offset + margin_x + 100, gender_y))

    save_button.center = (width // 2, y(0.88))
    save_button.draw(surface)

    if feedback_message:
        draw_text_centered(surface, feedback_message, FONT_SMALL, feedback_color, (width // 2, y(0.78)))

def settings_page(user: User, screen):
    global feedback_message, feedback_color, current_section
    global first_name_input, last_name_input, day_input, month_input, year_input
    global height_input, username_input, password_input
    #old_password_input, new_password_input
    global male_checkbox, female_checkbox

    # Initialize fields with user data
    first_name_input = TextInput(user.first_name)
    last_name_input = TextInput(user.last_name)
    year, month, day = user.date_of_birth.split("-")
    day_input = TextInput(day)
    month_input = TextInput(month)
    year_input = TextInput(year)
    height_input = TextInput(str(user.height))
    username_input = TextInput(user.username)
    password_input = TextInput("Password", password=True)
    #old_password_input = TextInput("Old Password", password=True)
    #new_password_input = TextInput("New Password", password=True)
    male_checkbox = Checkbox("Male", checked=(user.gender == 'Male'))
    female_checkbox = Checkbox("Female", checked=(user.gender == 'Female'))

    first_name_input.text = user.first_name
    last_name_input.text = user.last_name
    year, month, day = user.date_of_birth.split("-")
    day_input.text = day
    month_input.text = month
    year_input.text = year
    height_input.text = str(user.height)
    username_input.text = user.username

    while True:
        screen.fill(WHITE)
        width, height = screen.get_size()
        mouse_pos = pygame.mouse.get_pos()

        draw_nav_bar(screen, width)
        if current_section == 0:
            draw_profile_section(screen, width, height)
        elif current_section == 1:
            draw_serial_section (screen, width, height)

        save_button.update_hover(mouse_pos)
        back_button.update_hover(mouse_pos)
        for btn in nav_buttons:
            btn.update_hover(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                try:
                    stop_serial_reader()
                except NameError:
                    pass

                pygame.quit()
                sys.exit()

            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            else:
                for input_field in [first_name_input, last_name_input, day_input, month_input, year_input, height_input, username_input, password_input]: #old_password_input, new_password_input]:
                    input_field.handle_event(event)

                if male_checkbox.handle_event(event):
                    male_checkbox.checked = True
                    female_checkbox.checked = False
                if female_checkbox.handle_event(event):
                    female_checkbox.checked = True
                    male_checkbox.checked = False

                if current_section == 1:
                    handle_serial_events(event)

                refresh_button.update_hover(mouse_pos)
                start_serial_button.update_hover(mouse_pos)
                send_button.update_hover(mouse_pos)



                if save_button.is_clicked(event):
                    if password_input.text == "":
                        feedback_message = "Password must not be empty"
                        feedback_color = RED
                    else:
                        dob = f"{year_input.text.zfill(4)}-{month_input.text.zfill(2)}-{day_input.text.zfill(2)}"
                        datetime.strptime(dob, "%Y-%m-%d")
                        height_val = float(height_input.text.replace (",", "."))
                        gender = "Male" if male_checkbox.checked else "Female"
                        db = UserDatabase()
                        success, message = db.update_user_by_id(
                            user_id=user.id,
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

                for i, btn in enumerate(nav_buttons):
                    if btn.is_clicked(event):
                        if i in (2, 3):  # Back to Home or Logout
                            try:
                                stop_serial_reader()
                            except NameError:
                                pass

                        if i == 3:
                            from ui.login_page import login_page
                            login_page()
                        elif i == 2:
                            from ui.landing_page import landing_page
                            landing_page(user)
                        else:
                            current_section = i

        for input_field in [first_name_input, last_name_input, day_input, month_input, year_input, height_input, username_input, password_input]: # old_password_input, new_password_input]:
            input_field.update()

        pygame.display.flip()
        clock.tick(60)

