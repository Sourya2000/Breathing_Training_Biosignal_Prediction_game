import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


import pygame
from utils.data_base import UserDatabase
import time

# Pygame setup
pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 1000, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pulmonary Metrics History")

FONT = pygame.font.SysFont("Arial", 28)
SMALL_FONT = pygame.font.SysFont("Arial", 20)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (230, 230, 230)
RED = (220, 50, 50)
BLUE = (50, 120, 255)

user_id = 1  # Example user ID

# Fetch all metrics for a user
def get_all_metrics():
    """
    Retrieve all metrics for a given user from the database.
    """
    db = UserDatabase()
    db.cursor.execute("""
        SELECT id, user_id, date, fvc, fev1, ic, vc, frc, tv
        FROM metrics
        WHERE user_id = ?
        ORDER BY date DESC
    """, (user_id,))
    rows = db.cursor.fetchall()
    db.close()
    return rows


# Delete a record by ID
def delete_metric(record_id):
    """Delete a metric record from the database by its ID."""
    db = UserDatabase()
    db.cursor.execute("DELETE FROM metrics WHERE id = ?", (record_id,))
    db.conn.commit()
    db.close()

# Draw table and Delete buttons
def draw_table(rows, start_y=60):
    """Draw the metrics table on the screen."""
    start_x = 50
    col_widths = [60, 80, 100, 80, 80, 80, 80, 80, 80, 100]
 # last one for Delete
    headers = ["ID", "User ID", "Date", "FVC", "FEV1", "IC", "VC", "FRC", "TV", "Delete"]


    # Draw headers
    x = start_x
    for i, header in enumerate(headers):
        pygame.draw.rect(SCREEN, GRAY, (x-5, start_y-5, col_widths[i], 30))
        header_surf = SMALL_FONT.render(header, True, BLACK)
        SCREEN.blit(header_surf, (x + 5, start_y))
        x += col_widths[i]

    # Draw rows and Delete buttons
    row_buttons = []
    y = start_y + 30
    for row in rows:
        x = start_x
        for i, value in enumerate(row):
            value_surf = SMALL_FONT.render(str(value), True, BLACK)
            SCREEN.blit(value_surf, (x + 5, y))
            x += col_widths[i]

        # Delete button
        del_rect = pygame.Rect(x, y, col_widths[-1]-10, 25)
        pygame.draw.rect(SCREEN, RED, del_rect)
        del_text = SMALL_FONT.render("Delete", True, WHITE)
        SCREEN.blit(del_text, (x + 5, y))
        row_buttons.append((del_rect, row[0]))  # row[0] = ID

        y += 30

    return row_buttons

def wrap_text(text, font, max_width):
    """Split text into multiple lines so it fits within max_width."""
    words = str(text).split(' ')
    lines = []
    current_line = ""

    for word in words:
        test_line = current_line + word + " "
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            lines.append(current_line.strip())
            current_line = word + " "
    lines.append(current_line.strip())
    return lines


def show_statistics(screen, user, margin=30, duration=10):
    """Display the user's metrics history in a scrollable format."""
    screen_width = screen.get_width()
    screen_height = screen.get_height()
    db = UserDatabase()
    stats_rows = db.get_all_metrics(int(user.id))
    db.close()

    headers = ["Date", "Average Tidal Volume", "Forced Vital Capacity", "Forced Expiratory Volume in 1s",]
    num_cols = len(headers)
    col_width = (screen_width - margin * 2) // num_cols
    col_widths = [col_width] * num_cols

    start_x = margin
    start_y = margin

    clock = pygame.time.Clock()

    # STOP button
    button_width, button_height = 80, 40
    button_x = screen_width - button_width - margin
    button_y = screen_height - button_height - margin
    stop_button_rect = pygame.Rect(button_x, button_y, button_width, button_height)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if stop_button_rect.collidepoint(event.pos):
                    return

        screen.fill(WHITE)

        # Draw headers
        x = start_x
        for i, header in enumerate(headers):
            pygame.draw.rect(screen, GRAY, (x - 5, start_y - 5, col_widths[i], 30))
            header_surf = SMALL_FONT.render(header, True, BLACK)
            screen.blit(header_surf, (x + 5, start_y))
            x += col_widths[i]

        # Draw rows with wrapping
        y = start_y + 30
        for row in stats_rows:
            x = start_x
            row_height = 0  # track tallest cell in this row
            for i, value in enumerate(row):
                if isinstance(value, float):
                    value = f"{value:.4f}"

                wrapped_lines = wrap_text(value, SMALL_FONT, col_widths[i] - 10)
                line_height = SMALL_FONT.get_linesize()

                for line_index, line in enumerate(wrapped_lines):
                    value_surf = SMALL_FONT.render(line, True, BLACK)
                    screen.blit(value_surf, (x + 5, y + line_index * line_height))

                cell_height = len(wrapped_lines) * line_height
                row_height = max(row_height, cell_height)
                x += col_widths[i]

            y += row_height + 5  # move down for next row

        # STOP button
        pygame.draw.rect(screen, (200, 0, 0), stop_button_rect, border_radius=5)
        text_surf = SMALL_FONT.render("STOP", True, WHITE)
        text_rect = text_surf.get_rect(center=stop_button_rect.center)
        screen.blit(text_surf, text_rect)

        pygame.display.flip()
        clock.tick(30)




def main():
    clock = pygame.time.Clock()
    running = True

    while running:
        SCREEN.fill(WHITE)

        # Fetch the latest rows every frame
        rows = get_all_metrics()

        # Draw title
        title_surf = FONT.render("Pulmonary Metrics History", True, BLACK)
        SCREEN.blit(title_surf, (50, 10))

        # Draw table and get delete buttons
        buttons = draw_table(rows)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                for rect, record_id in buttons:
                    if rect.collidepoint(event.pos):
                        delete_metric(record_id)
                        break  # table will refresh automatically next frame

        pygame.display.flip()
        clock.tick(30)

    pygame.quit()

if __name__ == "__main__":
    main()
