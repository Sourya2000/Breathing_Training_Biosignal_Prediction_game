import pygame
import sys
import core.serial_reader as serial
from core.peak_analysis import PeakAnalysis
from ui.renderers.calibration_renderer import CalibrationRenderer
from utils.modify_serial_reader import modify_serial_reader
from config import GAME_PHASES, KEYBOARD_CONTROL, VERBOSE
from utils.data_base import UserDatabase

def run(screen, clock, user_id):
    calibration_data = {}
    running = True
    serial.start_serial_thread()

    # Button rectangles
    reset_rect = pygame.Rect(0, 0, 0, 0)
    start_rect = pygame.Rect(0, 0, 0, 0)
    back_rect  = pygame.Rect(0, 0, 0, 0) 

    # Initialize game phase variables and objects
    active_phase = "INTRO"
    countdown = GAME_PHASES[active_phase]["duration"]
    needs_start = GAME_PHASES[active_phase]["needs_start"]
    start_phase = False
    finish_phase = False
    sampling_started = False # To prevent multiple calls to start_offset_sampling
    sampling_stopped = False # To prevent multiple calls to stop_offset_sampling
    peak_analysis = PeakAnalysis()

    while running:
        if KEYBOARD_CONTROL:
            modify_serial_reader(serial=serial)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Start button
                if start_rect.collidepoint(event.pos):
                    start_phase = True

                # Reset button
                elif reset_rect.collidepoint(event.pos):
                    countdown = GAME_PHASES[active_phase]["duration"]
                    peak_analysis.reset_signal()
                    if needs_start:
                        start_phase = False
                    if active_phase == "INTRO":
                        sampling_started = False


                # Back button (leave calibration / go to previous screen)
                elif back_rect.collidepoint(event.pos):
                    return {}

        if not finish_phase:
            # Phases are active
            info_text = GAME_PHASES[active_phase]["message"] + f" ({int(countdown)}s)"
            if start_phase:
                if active_phase == "INTRO" and not sampling_started:
                    serial.start_offset_sampling()
                    sampling_started = True
                elif active_phase == "PEAK_ANALYZER" or active_phase == "F-SCORES":
                    peak_analysis.add_signal(serial.flow_rate)

                # If countdown is running, decrease it
                if countdown > 0:
                    countdown -= clock.get_time() / 1000
                else:
                    # When counter is zero, start new phase
                    # Initialize next phase
                    active_phase = GAME_PHASES[active_phase]["next"]

                    if active_phase is None:
                        info_text = "Finished phases."
                        finish_phase = True
                        continue
                    elif active_phase == "PEAK_ANALYZER":
                        calibration_data["f-scores"] = peak_analysis.get_f_scores()
                        print(calibration_data["f-scores"])
                        peak_analysis.reset_signal()
                    elif active_phase == "F-SCORES" and not sampling_stopped:
                        serial.stop_offset_sampling()
                        sampling_stopped = True

                    countdown = GAME_PHASES[active_phase]["duration"]
                    needs_start = GAME_PHASES[active_phase]["needs_start"]
                    if needs_start:
                        start_phase = False
                    else:
                        start_phase = True

        else:
            # All phases complete, save and send data to landing page
            peak = peak_analysis.get_peak()
            peak["n_peaks"] = peak["n_peaks"] * 2 # Because only 30 second sample is taken, double the number of peaks
            calibration_data["peak"] = peak

            # Save information to database
            db = UserDatabase()
            db.insert_new_training_data(
                user_id=user_id,
                tv=calibration_data["peak"]["mean_peak_height"],
                fvc=calibration_data["f-scores"]["FVC"],
                fev1=calibration_data["f-scores"]["FEV1"]
            ) 

            peak_analysis.reset_signal()
            return calibration_data

        screen.fill((0, 0, 0))
        CalibrationRenderer.render_plane(screen, serial.flow_rate)
        CalibrationRenderer.render_phases(screen, info_text, start_rect, reset_rect, back_rect)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


def calibration_game(user, screen, clock):
    """Runs the calibration game for the logged in user."""
    try:
        pygame.display.set_caption("Calibration")
        return run(screen, clock, user.id)
    except pygame.error as e:
        print(f"An error occurred: {e}")
        pygame.quit()
        sys.exit()
