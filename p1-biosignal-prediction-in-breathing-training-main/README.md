# BioSignal Prediction in Breathing Training

Goal: A gamified training tool for personalized breathing training

Objective: Design a medical training prototype for breathing

Purpose: Collect biosignal data from spirometer, calibrate and personalize user volume readings, play breathing game, log sessions and provide visual analysis tools.

Entry point: `project_root/main.py`

## Prerequisites

* Spirometer connected to the device running this code
* Operating System: Windows 10 or greater, Linux (Tested on Fedora 42)
* Runtime: `Python 3.10`
  * Warning ⚠️: For Windows, do use python from the windows store, instead install it from [python.org](http://www.python.org/)

## Installation

1. Clone repo and open terminal in repository root:

    ```bash
    git clone https://github.com/dr-shakya/ams-biosignal-prediction.git
    cd ams-biosignal-prediction
    ```

1. Create and activate virtual env:

    ```powershell
    python -m venv .venv

    # Linux
    source .venv/bin/activate
    # Windows: Using powershell
    .\.venv\Scripts\activate.ps1
    ```

1. Install dependencies:

    ```bash
    pip install -r requirements.txt
    ```

1. [Optional] For **testing**, create `.env` and copy the contents of `.env.example`. No need to create a .env file for simply running the game because default values from `config.py`.

1. Run the app:

    ```bash
    python project_root/main.py
    ```

## Features

* Realtime serial data acquisition using spirometer-btr which also allows user configurable sampling rate
* Calibration phase allows to calculate the offset in realtime based on Kalman-filter or Exponential Moving Average(EMA) and captures the current breathing pattern of user.
* Airplane based game driven by breathing and level based on user progression.
* User profiles, session logging and progression calculation based on exponential law of practice.
* Interactive visualization tools for analysis based on the individual logged data.

## Folder structure

``` tree
├── requirements.txt           # Python dependency list
├── .env.example               # Environment variables template
├── project_root/
│   ├── main.py                # Application entry point
│   ├── config.py              # Global configuration (Section below) and env load
│   ├── core/
│   │   ├── game.py            # Game state initialization, main loop, event handling
│   │   ├── renderer_logic.py  # Rendering layer for main game only (background, text, buttons, scaling, icons)
│   │   ├── game_state.py
│   │   ├── serial_reader.py   # Serial thread for sensor input, offset corrected
│   │   ├── calculate_gli_scores.py # GLI score calculation (FEV1, FVC, etc.)
│   │   ├── peak_analysis.py   # Executes peak detection in calibration game
│   │   ├── peak_analyzer.py   # Peak detection and FVC, FEV1 calculation
│   │   ├── show_game_over.py
│   │   ├── log.py             # Saves user logs in sessions folder
│   │   ├── offset_manager.py  # Creates EMA or Kalman offset corrector
│   │   ├── filters/           # Contains offset correctors
│   │   │   ├── abstract_offset.py           # Abstract class for offset filters
│   │   │   ├── exponential_moving_average.py# EMA implementation
│   │   │   ├── kalman.py                    # Kalman filter implementation
│   ├── ui/
│   │   ├── landing_page.py    # Start Game, Calibration, Archive, Main Menu
│   │   ├── login_page.py      # User login
│   │   ├── calibration_game.py# Calibration Logic with 3 phases
│   │   ├── interactive_graph_with_icon_toolbar.py # Visualization tools
│   │   ├── widgets.py         # UI primitives (Button, TextInput, etc.)
│   │   ├── renderers/
│   │   │   ├── calibration_renderer.py      # Renderers for calibration game
│   ├── utils/
│   │   ├── game_progression.py# Progression logic (exponential practice, GLI mapping)
│   ├── assets/
│   │   ├── fonts/             # Fonts used by UI
│   │   ├── images/            # Background and sprite images
│   ├── data/
│   │   ├── profiles.json
│   │   ├── sessions/          # Persisted user sessions, game logs
├── scripts/                   # Small python scripts for plot generation or testing
│   ├── build_dataset.py       # Create sample txt file with raw data
│   ├── test_kalman.py         # Plots for Kalman filter
│   ├── test_peak_analyzer.py  # Plots for peak analyzer
├── reports/
│   ├── Presentation.pdf       # Slides for final presentation
│   ├── BioSignal_Prediction_in_Breathing_Training.pdf # Final report
```

## Configurations

### Working with Environment Variables

* Create a file in the root folder of the project named `.env` and copy the contents of `.env.example`
* The content of the file includes:
  * `SERIAL_PORT`: Any specific port of your device. Example: COM3, /dev/ttyUSB1 etc
  * `BAUD_RATE`: Baud rate for serial reader. Example: 115200
  * `VERBOSE`: Set to `True` if you want to show logs in the terminal, else set to `False`
  * `TESTING`: Setting this to `True` will bypass the login screen and go directly main screen. Use only for testing
  * `KEYBOARD_CONTROL`: Set to `True` to overwrite spirometer data with keyboard up and down arrow
  * `NEED_CALIBRATION`: Set to `True` to require calibration before playing the main game

### Game Configuration

* Edit `project_root/config.py` to add further configuration.
* Important variables:
  * `TESTING` — set True to skip calibration and serial input for quick debugging.
  * `SERIAL_PORT`, `BAUD_RATE` — serial settings for device.
  * `FPS`
  * `TrackingState`
    * `TRAINING_PHASE`: Practice Until You Collect 5 Coins
    * `TRACKING_ACTIVE`: Tracking breaths
  * `SAMPLE_INTERVAL`: Interval for sampling value from Spirometer
  * `MAX_VOLUME`: Maps Screen such that top of screen has MAX_VOLUME
  * `MIN_VOLUME`: Maps Screen such that bottom of screen has MIN_VOLUME
  * `SCORE_TO_COMPLETE_GAME`: Coins required to complete game

## Resources

Resource links are added on the implementation file as comments

## Authors

<!-- Alphabetical Order -->
* [Aakash Khadka](mailto:aakash.khadka@st.ovgu.de)
* [Digbijaya Shakya](mailto:digbijaya.shakya@st.ovgu.de)
* [Max Neubauer](mailto:max.neubauer@st.ovgu.de)
* [Sourya Shome](mailto:sourya.shome@st.ovgu.de)
