import pygame
from core.game_logic import User
from config import TESTING
from ui.landing_page import landing_page
from ui.login_page import login_page

def main():
    pygame.init()
    if TESTING:
        user = User(1, "John", "Doe", "1990-01-15", "Male", 1.75, "ds")
        landing_page(user)
    else:
        login_page()

if __name__ == "__main__":
    main()
