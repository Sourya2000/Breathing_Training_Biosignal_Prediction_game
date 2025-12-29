import pygame
import os
from dotenv import load_dotenv

load_dotenv()
pygame.init()

# Globale Konfiguration
SERIAL_PORT = os.getenv('SERIAL_PORT', 'COM3')
BAUD_RATE = os.getenv('BAUD_RATE', 115200)
VERBOSE = os.getenv('VERBOSE', 'False').lower() == 'true'
TESTING = os.getenv('TESTING', 'False').lower() == 'true'
KEYBOARD_CONTROL = os.getenv('KEYBOARD_CONTROL', 'False').lower() == 'true'
NEED_CALIBRATION = os.getenv('NEED_CALIBRATION', 'True').lower() == 'true'
FLOW_SCALING = 5.0
CALIBRATION_TIME = 10  # Sekunden
PROFILE_PATH = 'data/profiles.json' # you might need to put 'project_root/data/profiles.json' ?
SESSION_DIR = 'data/sessions/'

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 120

BG_COLOR = (240, 245, 250)
BUTTON_COLOR = (100, 149, 237)
TEXT_COLOR = (30, 30, 30)

# Colors
WHITE = (255, 255, 255)
LIGHT_BLUE = (53, 127, 140)
DARK_BLUE = (26, 96, 108)
BLACK = (0, 0, 0)
GRAY = (170, 170, 170)
BLUE_HOVER = (26, 96, 108)
RED = (200, 50, 50)
GREEN = (50, 160, 50)

# Fonts
FONT_BIG = pygame.font.SysFont(None, 48)
FONT_MEDIUM = pygame.font.SysFont(None, 36)
FONT_SMALL = pygame.font.SysFont(None, 24)

clock = pygame.time.Clock()

GRAVITY = 1
MAX_JUMP_HEIGHT = 300
FLOW_SAMPLE_INTERVAL = 50

WIDTH, HEIGHT = 800, 600
# FPS = 60
SAMPLE_INTERVAL = 0.01  # 10 ms
MAX_VOLUME = 1.0      # liters (max above baseline)
MIN_VOLUME = -0.5      # liters (25% of MAX_VOLUME below baseline)
BREATH_PERIOD = 5.0     # seconds per full inhale-exhale cycle
NOISE_THRESHOLD = 0.02  # L/s
ZERO_SNAP_VOL = 0.03    # L
SMOOTHING_FACTOR = 0.7

CURRENT_LEVEL_BREATHING = 30
FRAME_DELAY = 120       # for animation

SCORE_TO_COMPLETE_GAME = 10 if TESTING else 50
TRAINING_LIVES_ALLOWED = 5

TrackingState = {
    "INITIALIZING": "Waiting for the first full breath cycle",
    "READY_TO_TRACK": "Waiting for the next inhale to start.",
    "TRAINING_PHASE": "Practice Until You Collect 5 Coins",
    "TRACKING_ACTIVE": "Tracking Breaths"
}

GAME_PHASES = {
    "INTRO": {
        "message": "Put the Spirometer away.",
        "duration": 10, 
        "next": "F-SCORES",
        "needs_start": True
    },
    "F-SCORES": {
        "message": "Try to breath in and out deeply.",
        "duration": 20,
        "needs_start": True,
        "next": "PEAK_ANALYZER"
    },
    "PEAK_ANALYZER": {
        "message": "Try to breath normally.",
        "duration": 30,
        "next": None,
        "needs_start": True
    }
}