def show_game_over(screen, clock, user):
    import pygame
    from core.game import start_game
    from ui.landing_page import landing_page
    from ui.widgets import Button
    from config import TEXT_COLOR, LIGHT_BLUE, DARK_BLUE

    font = pygame.font.SysFont(None, 72)
    small_font = pygame.font.SysFont(None, 36)

    running = True

    width, height = screen.get_size()

    # Initial button setup
    btn_width = 200
    btn_height = 60
    spacing = 40
    btn_y = height // 2 + 40

    play_again_center = (width // 2 - btn_width // 2 - spacing, btn_y)
    landing_page_center = (width // 2 + btn_width // 2 + spacing, btn_y)

    play_again_btn = Button("Play Again", play_again_center, small_font, TEXT_COLOR, TEXT_COLOR,
                            bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True)
    other_btn = Button("Landing Page", landing_page_center, small_font, TEXT_COLOR, TEXT_COLOR,
                       bg_color=LIGHT_BLUE, hover_bg=DARK_BLUE, rounded=True)

    while running:
        width, height = screen.get_size()

        # Recenter buttons if window is resized
        btn_y = height // 2 + 40
        play_again_btn.center = (width // 2 - btn_width // 2 - spacing, btn_y)
        other_btn.center = (width // 2 + btn_width // 2 + spacing, btn_y)

        screen.fill((0, 0, 0))  # optional if using overlay
        overlay = pygame.Surface((width, height))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        # Title
        text = font.render("Game Over", True, (255, 255, 255))
        text_rect = text.get_rect(center=(width // 2, height // 2 - 60))
        screen.blit(text, text_rect)

        # Draw buttons (this sets their .rect)
        play_again_btn.draw(screen)
        other_btn.draw(screen)

        # Hover updates (after draw)
        mouse_pos = pygame.mouse.get_pos()
        play_again_btn.update_hover(mouse_pos)
        other_btn.update_hover(mouse_pos)

        # Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)

            elif play_again_btn.is_clicked(event):
                start_game(profile=None)
                return

            elif other_btn.is_clicked(event):
                landing_page(user)
                return

        pygame.display.flip()
        clock.tick(30)