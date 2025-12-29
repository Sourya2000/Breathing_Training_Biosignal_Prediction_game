from config import *
import time
import copy
import math 
import pygame

class GameState:
    """
    Manages the state of the game, including player stats and coin positions."""
    __smooth_volume = 0.0

    @staticmethod
    def coin(game_state, renderer):
        """Handles coin movement, collection, and life/score updates."""
        width, height = renderer.screen.get_size()
        # peaks_per_minute = 13
        breath_period = 60.0 / renderer.n_peaks
        if breath_period > 0 and FPS > 0:
            wave_speed_pps = width / breath_period
            scroll_speed = wave_speed_pps / FPS
        else:
            scroll_speed = 0

        player_x = renderer.screen.get_width() // 4
        player_y = renderer.volume_to_y(game_state['volume'], renderer.screen.get_height(), custom_offset=True)
        player_radius = game_state['ball_radius']

        is_training = (game_state.get('tracking_state') == TrackingState['TRAINING_PHASE'])

        for coin in game_state['coins']:
            coin['pos'] = (coin['pos'][0] - scroll_speed, coin['pos'][1])

            if coin['collected']: # Simplified check
                continue

            coin_x, coin_y = coin['pos']
            dx = coin_x - player_x
            dy = coin_y - player_y
            distance_squared = dx * dx + dy * dy

            if distance_squared < (player_radius * 2 + 10) ** 2: 
                coin['collected'] = True
                if is_training:
                    game_state['training_lives'] += 1
                    if game_state['training_lives'] >= TRAINING_LIVES_ALLOWED:
                        game_state['tracking_state'] = TrackingState['TRACKING_ACTIVE']
                else:
                    game_state['score'] += 1

        coins_to_keep = []
        lives_to_lose = 0
        for c in game_state['coins']:
            if c['pos'][0] <= -10 and not c['collected']:
                if not is_training:
                    lives_to_lose += 1
            elif not c['collected']:
                coins_to_keep.append(c)

        if not is_training and lives_to_lose > 0:
            game_state['lives'] -= lives_to_lose

        game_state['coins'] = coins_to_keep


    @staticmethod
    def update(game_state, sr):
        """Updates the game state based on the current flow rate and time elapsed.
          Accumulation method for time management and smoothing for volume changes.
        """

        game_state['accumulator'] += (1 / FPS) / SAMPLE_INTERVAL
        flow_rate = game_state.get('previous_flow', 0.0)

        while game_state['accumulator'] >= 1:
            # time.sleep(0.2)  # Slight delay to prevent CPU overload
            flow_rate = sr.flow_rate

            game_state['volume'] += flow_rate * SAMPLE_INTERVAL
            GameState.__smooth_volume += (game_state['volume'] - GameState.__smooth_volume) * SMOOTHING_FACTOR

            if abs(game_state['volume']) < ZERO_SNAP_VOL and flow_rate == 0.0:
                GameState.__smooth_volume = 0.0

            game_state['volume'] = max(MIN_VOLUME, min(GameState.__smooth_volume, MAX_VOLUME))

            game_state['previous_flow'] = flow_rate
            game_state['sample_counter'] += 1
            game_state['accumulator'] -= 1

        return game_state