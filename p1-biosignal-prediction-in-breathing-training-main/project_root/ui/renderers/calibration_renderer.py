import pygame

from config import *  # expects: WHITE, BLACK, DARK_BLUE, LIGHT_BLUE, FONT_MEDIUM, FLOW_SCALING, SAMPLE_INTERVAL, FRAME_DELAY
from utils.text_render import create_splitted_lines

TOP_SECTION_RATIO = 0.90
BOTTOM_SECTION_RATIO = 0.10
BTN_WIDTH_RATIO = 0.1
BTN_DIMENSION = 20


class CalibrationRenderer:
    """Renders the calibration game screen with animated plane and buttons."""
    __smooth_y_position = 0
    __previous_top_height = 0

    # --- plane animation state ---
    __plane_frames = None
    __current_frame = 0
    __last_frame_time = 0 # ms
    __PLANE_SIZE = (90, 90) # width, height
    __assets_loaded = False

    # --- top background (stretch-to-fill) ---
    __top_bg_original = None
    __top_bg_scaled = None
    __last_top_size = (0, 0)
    __TOP_BG_PATH = "project_root/assets/images/sky.jpg"

    @staticmethod
    def render_plane(screen, flow_rate):
        """Render the top section with animated plane based on flow rate."""
        width, height = screen.get_size()
        top_height = int(height * TOP_SECTION_RATIO)

        # draw top background image (stretched to fill)
        CalibrationRenderer.__ensure_top_bg_scaled(screen)
        screen.blit(CalibrationRenderer.__top_bg_scaled, (0, 0))

        # compute smoothed vertical position
        y_pos = CalibrationRenderer.__assign_vertical_position(flow_rate, top_height)

        # draw plane centered horizontally
        x_center = width // 2
        plane_surf = CalibrationRenderer.__get_animated_plane_surface()
        plane_rect = plane_surf.get_rect(center=(x_center, y_pos))
        screen.blit(plane_surf, plane_rect)

    @staticmethod
    def render_phases(screen, info_text, start_rect, reset_rect, back_rect):
        """Render the bottom section with buttons and phase info text."""
        width, height = screen.get_size()
        bottom_rect = pygame.Rect(0, int(height * TOP_SECTION_RATIO), width, int(height * BOTTOM_SECTION_RATIO))
        pygame.draw.rect(screen, WHITE, bottom_rect)

        button_width = int(width * BTN_WIDTH_RATIO)
        button_height = bottom_rect.height - BTN_DIMENSION
        button_y = int(height * TOP_SECTION_RATIO) + (bottom_rect.height - button_height) // 2

        # Start button (left)
        start_x = BTN_DIMENSION
        start_rect.update(start_x, button_y, button_width, button_height)
        CalibrationRenderer.__render_button(screen, start_rect, "Start")

        # Reset button (next to start)
        reset_x = start_x + button_width + BTN_DIMENSION
        reset_rect.update(reset_x, button_y, button_width, button_height)
        CalibrationRenderer.__render_button(screen, reset_rect, "Reset")

        # Back button (right-aligned)
        back_x = width - BTN_DIMENSION - button_width
        back_rect.update(back_x, button_y, button_width, button_height)
        CalibrationRenderer.__render_button(screen, back_rect, "Back")

        # Phase progress text between Reset and Back
        text_x = reset_x + button_width + BTN_DIMENSION
        text_area_width = max(0, back_x - BTN_DIMENSION - text_x)

        CalibrationRenderer.__progress_text(
            screen=screen,
            info_text=info_text,
            text_x_position=text_x,
            area_width=text_area_width,
            btn_height=height,
        )

    # ----- Private helpers -----
    @staticmethod
    def __assign_vertical_position(flow_rate, top_height):
        center_y = top_height // 2
        SCALING = FLOW_SCALING * (top_height / 10)
        scaled_y = int(center_y - (flow_rate * SCALING))

        # Reset position when screen size changes by checking for previous height
        if CalibrationRenderer.__previous_top_height != top_height:
            CalibrationRenderer.__previous_top_height = top_height
            CalibrationRenderer.__smooth_y_position = center_y

        # Smooth movement (exponential moving average)
        if CalibrationRenderer.__smooth_y_position == 0:
            CalibrationRenderer.__smooth_y_position = center_y
        else:
            CalibrationRenderer.__smooth_y_position += (
                scaled_y - CalibrationRenderer.__smooth_y_position
            ) * SAMPLE_INTERVAL

        return int(CalibrationRenderer.__smooth_y_position)

    @staticmethod
    def __render_button(screen, button_rect, text):
        mouse_position = pygame.mouse.get_pos()
        btn_color = DARK_BLUE if mouse_position and button_rect.collidepoint(mouse_position) else LIGHT_BLUE
        pygame.draw.rect(screen, btn_color, button_rect, border_radius=8)
        btn_text = FONT_MEDIUM.render(text, True, WHITE)
        btn_text_rect = btn_text.get_rect(center=button_rect.center)
        screen.blit(btn_text, btn_text_rect)

    @staticmethod
    def __progress_text(screen, info_text, text_x_position, area_width, btn_height):
        rendered_lines = create_splitted_lines(text=info_text, font=FONT_MEDIUM, max_width=area_width)
        y = int(btn_height * TOP_SECTION_RATIO) + BTN_DIMENSION
        for line in rendered_lines:
            line_surface = FONT_MEDIUM.render(line.strip(), True, BLACK)
            screen.blit(line_surface, (text_x_position + 5, y))
            y += line_surface.get_height() + 5

    @staticmethod
    def __ensure_top_bg_scaled(screen):
        """Load and stretch the top background image to the current top section size."""
        width, height = screen.get_size()
        top_height = int(height * TOP_SECTION_RATIO)
        top_size = (width, top_height)

        if CalibrationRenderer.__top_bg_original is None:
            try:
                CalibrationRenderer.__top_bg_original = pygame.image.load(
                    CalibrationRenderer.__TOP_BG_PATH
                ).convert()
            except FileNotFoundError:
                # Fallback to a white 1x1 surface
                surf = pygame.Surface((1, 1))
                surf.fill(WHITE)
                CalibrationRenderer.__top_bg_original = surf

        if (CalibrationRenderer.__top_bg_scaled is None or
            CalibrationRenderer.__last_top_size != top_size):
            CalibrationRenderer.__top_bg_scaled = pygame.transform.smoothscale(
                CalibrationRenderer.__top_bg_original, top_size
            )
            CalibrationRenderer.__last_top_size = top_size

    @staticmethod
    def __ensure_plane_frames_loaded():
        """Lazy-load plane frames plane1.png, plane2.png, ..."""
        if CalibrationRenderer.__assets_loaded:
            return

        frames = []
        i = 1
        while True:
            path = f"project_root/assets/images/plane_animated/plane{i}.png"
            try:
                img = pygame.image.load(path).convert_alpha()
                frames.append(img)
                i += 1
            except FileNotFoundError:
                break

        # Fallback: if no frames found, make a simple placeholder surface
        if not frames:
            placeholder = pygame.Surface(CalibrationRenderer.__PLANE_SIZE, pygame.SRCALPHA)
            pygame.draw.polygon(
                placeholder,
                (0, 128, 255),
                [
                    (0, CalibrationRenderer.__PLANE_SIZE[1] // 2),
                    (CalibrationRenderer.__PLANE_SIZE[0] - 10, 10),
                    (CalibrationRenderer.__PLANE_SIZE[0] - 10, CalibrationRenderer.__PLANE_SIZE[1] - 10),
                ],
            )
            frames = [placeholder]

        CalibrationRenderer.__plane_frames = frames
        CalibrationRenderer.__current_frame = 0
        CalibrationRenderer.__last_frame_time = pygame.time.get_ticks()
        CalibrationRenderer.__assets_loaded = True

    @staticmethod
    def __get_animated_plane_surface():
        """Return the current frame (scaled) and advance animation if needed."""
        CalibrationRenderer.__ensure_plane_frames_loaded()
        now = pygame.time.get_ticks()
        if now - CalibrationRenderer.__last_frame_time >= FRAME_DELAY:
            CalibrationRenderer.__current_frame = (CalibrationRenderer.__current_frame + 1) % len(
                CalibrationRenderer.__plane_frames
            )
            CalibrationRenderer.__last_frame_time = now

        frame = CalibrationRenderer.__plane_frames[CalibrationRenderer.__current_frame]
        if frame.get_size() != CalibrationRenderer.__PLANE_SIZE:
            frame = pygame.transform.smoothscale(frame, CalibrationRenderer.__PLANE_SIZE)
        return frame
