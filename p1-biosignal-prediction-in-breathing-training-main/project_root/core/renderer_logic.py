import pygame
import time
from config import *
import math

class Renderer:
    """A class dedicated to handling all rendering operations for the main game."""
    def __init__(self, screen, calibration_data):
        self.screen = screen
        self.calibration_data = calibration_data
        self.width, self.height = self.screen.get_size()
        self.font = pygame.font.SysFont(None, 36)

        # Load all plane frames
        self.player_frames = []
        i = 1
        while True:
            try:
                img = pygame.image.load(f"project_root/assets/images/plane_animated/plane{i}.png").convert_alpha()
                self.player_frames.append(img)
                i += 1
            except FileNotFoundError:
                break  # stop when no more planeX.png files exist

        # Load coin frames
        self.coin_frames = []
        j = 1
        while True:
            try:
                coin_img = pygame.image.load(
                    f"project_root/assets/images/coin_animated/coin{j}.png"
                ).convert_alpha()
                self.coin_frames.append(coin_img)
                j += 1
            except FileNotFoundError:
                break  # stop when no more coinX.png files exist

        # Coin animation state
        self.coin_current_frame = 0
        self.coin_last_frame_time = pygame.time.get_ticks()
        self.coin_frame_delay = 120  # ms between coin frames (tweak if you want faster/slower)
        self.coin_size = 30          # px (≈ your old 10px circle radius -> 20px diameter)


        self.current_frame = 0
        self.last_frame_time = pygame.time.get_ticks()  # ms timer

        self.bg_original = pygame.image.load("project_root/assets/images/sky.jpg").convert()
        self.bg_scaled = pygame.transform.scale(self.bg_original, (self.width, self.height))

        self.last_phase_at_edge = 0.0
        self.last_spawn_time = 0.0
        if not TESTING:
            self.mean_peak = calibration_data['peak']['mean_peak_height']
            self.n_peaks = calibration_data['peak']['n_peaks']
        else:
            self.mean_peak = 0.5 
            self.n_peaks = 10

                # phase / spawn bookkeeping
        self.last_phase = None
        self.last_peak_time = 0.0
        self.last_valley_time = 0.0
        self._last_time = time.time()



    def _phase(self, t, period):
        """Return phase in [0, 2π)."""
        return (t * 2 * math.pi / period) % (2 * math.pi)

    def _crossed(self, prev_phase, curr_phase, target_phase):
        """
        True if we advanced past target_phase when going from prev_phase -> curr_phase
        on the unit circle (handles wrap-around).
        """
        if prev_phase is None:
            return False
        advance = (curr_phase - prev_phase) % (2 * math.pi)
        rel = (target_phase - prev_phase) % (2 * math.pi)
        return 0 < rel <= advance

    def draw_testing_lines(self):
        """Draws horizontal reference lines at 0L and 0.1L for testing."""
        width, height = self.screen.get_size()
        y_zero_volume = self.volume_to_y(0.0, height)
        pygame.draw.line(self.screen, (0, 0, 255), (0, y_zero_volume), (width, y_zero_volume), 2) 
        y_point_one_volume = self.volume_to_y(-0.1, height)
        pygame.draw.line(self.screen, (255, 0, 0), (0, y_point_one_volume), (width, y_point_one_volume), 2)

    def ensure_size_assets(self):
        """Ensure background and other assets match current screen size."""
        current_width, current_height = self.screen.get_size()
        if (current_width, current_height) != (self.width, self.height):
            self.width, self.height = current_width, current_height
            self.bg_scaled = pygame.transform.scale(self.bg_original, (self.width, self.height))

    def volume_to_y(self, volume, height, custom_offset=False):
        """
        Converts volume to Y-coordinate with a SMOOTH transition between speed zones.
        """
        baseline_y = height * 0.75
        inhalation_range = baseline_y
        exhalation_range = height - baseline_y

        if volume >= 0:
            return baseline_y - (volume / MAX_VOLUME) * inhalation_range
        else: # volume < 0
            if custom_offset:
                if volume >= -0.1:
                    return baseline_y - (volume / MAX_VOLUME) * inhalation_range
                else:
                    fast_zone_y = baseline_y - (-0.1 / MAX_VOLUME) * inhalation_range
                    
                    deep_exhale_volume = abs(volume) - 0.1
                    
                    slow_movement_pixels = (deep_exhale_volume / abs(MIN_VOLUME)) * exhalation_range
                    
                    return fast_zone_y + slow_movement_pixels
            else:
                return baseline_y + (abs(volume) / abs(MIN_VOLUME)) * exhalation_range

    def detect_peaks_and_valleys(self, path_points):
        coins = []
        for i in range(1, len(path_points) - 1):
            x, y = path_points[i]
            if y < path_points[i - 1][1] and y < path_points[i + 1][1]:
                coins.append({'pos': (x, y - 20), 'collected': False, 'missed': False})
            elif y > path_points[i - 1][1] and y > path_points[i + 1][1]:
                coins.append({'pos': (x, y + 20), 'collected': False, 'missed': False})
        return coins


    def draw_coins(self, coins):
        if self.coin_frames:
            # advance animation
            now = pygame.time.get_ticks()
            if now - self.coin_last_frame_time >= FRAME_DELAY:
                self.coin_current_frame = (self.coin_current_frame + 1) % len(self.coin_frames)
                self.coin_last_frame_time = now

            # scale current frame once, then blit for all coins
            current = self.coin_frames[self.coin_current_frame]
            scaled_coin = pygame.transform.scale(current, (self.coin_size, self.coin_size))
            rect = scaled_coin.get_rect()

            for coin in coins:
                if not coin['collected'] and not coin.get('missed', False):
                    rect.center = (int(coin['pos'][0]), int(coin['pos'][1]))
                    self.screen.blit(scaled_coin, rect)
        else:
            # fallback: original yellow circles
            for coin in coins:
                if not coin['collected'] and not coin.get('missed', False):
                    pygame.draw.circle(self.screen, (255, 223, 0), coin['pos'], 10)

    # Not in use
    def draw_baseline(self):
        """Draws the zero-volume baseline."""
        width, height = self.screen.get_size()
        baseline_y = self.volume_to_y(-0.5, height)
        pygame.draw.line(self.screen, RED, (0, baseline_y), (width, baseline_y), 1)

    #Not in use
    def draw_player(self, volume, tracking_state, ball_radius):
        """Draws the player's ball."""
        width, height = self.screen.get_size()
        ball_x = width // 4
        ball_y = self.volume_to_y(volume, height)
        ball_color = (255, 120, 120) if tracking_state == TrackingState['TRACKING_ACTIVE'] else (120, 120, 120)
        pygame.draw.circle(self.screen, ball_color, (ball_x, int(ball_y)), ball_radius)

    def draw_player_icon(self, volume, ball_radius, _unused_icon_image=None):
        """Draw animated player plane."""
        width, height = self.screen.get_size()
        icon_x = width // 4
        icon_y = self.volume_to_y(volume, height)

        # Update frame every 60ms
        now = pygame.time.get_ticks()
        if now - self.last_frame_time >= FRAME_DELAY:
            self.current_frame = (self.current_frame + 1) % len(self.player_frames)
            self.last_frame_time = now

        # Scale current frame
        scaled_icon = pygame.transform.scale(self.player_frames[self.current_frame], (ball_radius * 4, ball_radius * 4))
        icon_rect = scaled_icon.get_rect(center=(icon_x, int(icon_y)))
        self.screen.blit(scaled_icon, icon_rect)

    def draw_hud(self, game_state):
        """Draws the Heads-Up Display (text information)."""
        # Target score at top
        target_text = self.font.render(f"Target Score: {SCORE_TO_COMPLETE_GAME} Coins", True, TEXT_COLOR)
        self.screen.blit(target_text, (20, 20))

        vol_text = self.font.render(f"Volume: {game_state['volume']:.2f} L", True, TEXT_COLOR)
        self.screen.blit(vol_text, (20, 60))

        status_text = self.font.render(game_state['tracking_state'], True, (200, 200, 0))
        self.screen.blit(status_text, (20, 100))

        is_training = (game_state['tracking_state'] == TrackingState.get('TRAINING_PHASE', "Practice Until You Collect 5 Coins"))
        if is_training:
            score_text = self.font.render(f"Training: {game_state.get('training_lives', 0)}/{TRAINING_LIVES_ALLOWED}", True, (0, 255, 0))
            self.screen.blit(score_text, (20, 140))
            lives_text = self.font.render(f"Lives: {game_state['lives']}", True, (255, 100, 100))
            self.screen.blit(lives_text, (20, 180))
        else:
            score_text = self.font.render(f"Score: {game_state['score']}", True, (0, 255, 0))
            self.screen.blit(score_text, (20, 140))
            lives_text = self.font.render(f"Lives: {game_state['lives']}", True, (255, 100, 100))
            self.screen.blit(lives_text, (20, 180))



    def draw_stop_button(self):
        button_width, button_height = 80, 40
        # position 20px from top-right edge
        x = self.width - button_width - 20
        y = 20
        rect = pygame.Rect(x, y, button_width, button_height)
        pygame.draw.rect(self.screen, (200, 0, 0), rect, border_radius=5)

        text_surf = self.font.render("STOP", True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=rect.center)
        self.screen.blit(text_surf, text_rect)

        return rect  # so main loop can detect clicks
    
    def draw_reset_button(self):
        button_width, button_height = 80, 40
        # position 80px from top
        x = self.width - button_width - 20
        y = 80
        rect = pygame.Rect(x, y, button_width, button_height)
        pygame.draw.rect(self.screen, GREEN, rect, border_radius=5)

        text_surf = self.font.render("RESET", True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=rect.center)
        self.screen.blit(text_surf, text_rect)

        return rect  # so main loop can detect clicks

   

    def draw_path_and_spawn_coins(self, game_state):
        """Draws the breathing path and spawns coins at peaks/valleys."""
        width, height = self.screen.get_size()
        path_points = []

        now = time.time()
        t = now - game_state['start_time']

        baseline_y = height * 0.75
        inhalation_range = baseline_y
        period = 60.0 / self.n_peaks
        amp = self.mean_peak
        if amp <= 0:
            return []

        # ---- build path ----
        for x in range(width):
            phase = (t + (x / width) * period) * 2 * math.pi / period
            target_vol = amp * (math.sin(phase) + 1) / 2
            y = baseline_y - (target_vol / MAX_VOLUME) * inhalation_range
            path_points.append((x, y))

        # ---- RECOMPUTE coin x from time (perfect lock) + place on curve ----
        edge_x = width - 1
        keep = []
        for c in game_state['coins']:
            if c.get('collected') or c.get('missed') or 'spawn_t' not in c:
                continue

            # x(t): same scroll relation as the path
            x = edge_x - ((t - c['spawn_t']) / period) * edge_x
            if x > -self.coin_size:
                # y(t, x): recompute from the SAME path equation at this x
                phase_x = (t + (x / width) * period) * 2 * math.pi / period
                target_vol = amp * (math.sin(phase_x) + 1) / 2
                y_path = baseline_y - (target_vol / MAX_VOLUME) * inhalation_range

                # small visual nudge: above peaks, below valleys (set to 0 for exact)
                kind = c.get('kind')
                if kind == 'peak':
                    offset = -self.coin_size * 0.5   # sit above the line
                elif kind == 'valley':
                    offset =  self.coin_size * 0.5   # sit below the line
                else:
                    offset = 0

                c['pos'] = (x, y_path + offset)
                keep.append(c)
        game_state['coins'] = keep

        if t < period / 4.0:
            self._prev_phase = (t * 2 * math.pi / period) % (2 * math.pi)
            return path_points
        # ---- spawn at peak/valley times (same as before, but store kind) ----
        curr_phase = (t * 2 * math.pi / period) % (2 * math.pi)
        prev_phase = getattr(self, "_prev_phase", None)

        def crossed(prev_p, cur_p, target):
            if prev_p is None:
                return False
            adv = (cur_p - prev_p) % (2 * math.pi)
            rel = (target - prev_p) % (2 * math.pi)
            return 0 < rel <= adv

        PEAK, VALLEY = math.pi/2, 3*math.pi/2
        cooldown = period * 0.45

        # peak
        if crossed(prev_phase, curr_phase, PEAK) and (now - getattr(self, "_last_peak", 0)) > cooldown:
            y_peak = baseline_y - (amp / MAX_VOLUME) * inhalation_range
            game_state['coins'].append({
                'pos': (edge_x, y_peak),
                'spawn_t': t,
                'kind': 'peak',              # <— tag
                'collected': False,
                'missed': False
            })
            self._last_peak = now

        # valley
        if crossed(prev_phase, curr_phase, VALLEY) and (now - getattr(self, "_last_valley", 0)) > cooldown:
            y_valley = baseline_y
            game_state['coins'].append({
                'pos': (edge_x, y_valley),
                'spawn_t': t,
                'kind': 'valley',            # <— tag
                'collected': False,
                'missed': False
            })
            self._last_valley = now

        self._prev_phase = curr_phase
        return path_points





    def draw_all(self, game_state, path_points):
        """Calls all the individual drawing functions."""
        self.ensure_size_assets()
        self.screen.blit(self.bg_scaled, (0, 0))
        
    
        if len(path_points) > 1:
            pygame.draw.lines(self.screen, LIGHT_BLUE, False, path_points, 2)
        self.draw_coins(game_state['coins'])
        if TESTING:
            self.draw_testing_lines()

        self.draw_player_icon(game_state['volume'], game_state['ball_radius'], None) #self.player_icon)
        self.draw_hud(game_state)
        stop_rect = self.draw_stop_button()
        reset_rect = self.draw_reset_button()
        pygame.display.flip()
        return stop_rect, reset_rect  # modify draw_all to return it