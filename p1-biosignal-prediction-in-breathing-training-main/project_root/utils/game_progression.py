import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import math
from config import *
from core.calculate_gli_scores import get_gli_scores
from core.game_logic import User
from utils.data_base import UserDatabase


def exponential_practice_with_steps(n, T_inf, T1, k, tolerance=0.01):
    """
    Computes the expected response time on practice trial n
    using the exponential law of practice, and calculates the
    number of practice trials required to be within a specified
    tolerance of T_inf.

    Newell & Rosenbloom (1981), Equation 2:
        E(RT_N)_E = A_E + B_E * e^(-a * N)

    Mapping to this implementation:
        A_E  -> T_inf        (asymptotic RT after learning)
        B_E  -> T1 - T_inf   (change from first trial to asymptote)
        a    -> k            (learning rate constant)
        N    -> n            (practice trial number; here n=0 is first trial)

    Parameters:
        n         : int or float
                    Practice trial number (n=0 is the first trial)
        T_inf     : float
                    Asymptotic RT after learning
        T1        : float
                    RT at the first trial
        k         : float
                    Learning rate constant
        tolerance : float
                    Fraction of initial gap allowed (default 0.01 = 1%)

    Returns:
        tuple:
            float : Expected RT at trial n
            int   : Number of trials needed to be within tolerance of T_inf
    """
    
    predicted_rt = T_inf + (T1 - T_inf) * math.exp(-k * n)
    steps_needed = math.ceil(-math.log(tolerance) / k)
    return predicted_rt, steps_needed

# print(exponential_practice_with_steps(10, 4.0, 2.5, 0.1))  # Should print 2.5



def user_progression(user, initial_tidal_volume, nth_trial = CURRENT_LEVEL_BREATHING):
    gli_dict = get_gli_scores(user.date_of_birth, user.gender, user.height)
    
    # print(gli_dict)
    db = UserDatabase()
    number_of_sessions = db.count_all_trainings_of_user(user.id)
    if number_of_sessions == 0:
        n = 1
    else:
        n = number_of_sessions + 1
    tidal_volume_target_for_today = exponential_practice_with_steps(n, gli_dict["tv"], float(initial_tidal_volume), 0.1)[0]

    if VERBOSE:
        print(f"GLI Scores for USER:")
        for key, value in gli_dict.items():
            print(f"  {key}: {value}")
        print(f"Tidal Volume Target for Trial {nth_trial}: {tidal_volume_target_for_today}")

    previous_tidal_volume = 0
    if (number_of_sessions > 0):
        previous_tidal_volume = db.get_latest_tv_for_user(user.id)[0][2]
    if previous_tidal_volume > tidal_volume_target_for_today:
        tidal_volume_target_for_today = (previous_tidal_volume + tidal_volume_target_for_today) / 2

    
    return tidal_volume_target_for_today
# print("test")
# print(user_progression(User(1, "John", "Doe", "1990-01-15", "Male", 175, "ds"), 0.4))  # Example usage