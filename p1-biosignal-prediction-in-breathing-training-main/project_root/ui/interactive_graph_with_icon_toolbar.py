
import pygame
import sys
import math
import csv
import os

class InteractiveGraph:
    def __init__(self, screen_width=800, screen_height=600, x_data=None, y_data=None):
        pygame.init()
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("Interactive Graph Viewer")
        self.font = pygame.font.SysFont(None, 18)
        self.clock = pygame.time.Clock()

        self.x_data = x_data if x_data else []
        self.y_data = y_data if y_data else []
        self.labels = []

        self.offset_x = 0
        self.offset_y = 0
        self.scale = 1.0
        self.dragging = False
        self.zoom_rect = None
        self.mouse_start = None
        self.mode = 'move'

        self.show_coordinates = True
        self.show_points = False 

        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.BLUE = (0, 0, 255)
        self.GRAY = (220, 220, 220)
        self.DARK_GRAY = (180, 180, 180)

        self.toolbar_buttons = [
            {"icon": "project_root/assets/images/icon_reset.png", "tooltip": "Reset View", "key": "r"},
            {"icon": "project_root/assets/images/icon_move.png", "tooltip": "Move Mode", "key": "m"},
            {"icon": "project_root/assets/images/icon_zoom.png", "tooltip": "Zoom Mode", "key": "z"},
            {"icon": "project_root/assets/images/icon_save.png", "tooltip": "Save PNG", "key": "s"},
            #{"icon": "project_root/assets/images/icon_add.png", "tooltip": "Add Point", "key": "a"},
            #{"icon": "project_root/assets/images/icon_coords.png", "tooltip": "Toggle Coords", "key": "c"},
            {"icon": "project_root/assets/images/icon_points.png", "tooltip": "Toggle Points", "key": "p"},
        ]
        self.BUTTON_WIDTH = 40
        self.BUTTON_HEIGHT = 40
        self.BUTTON_PADDING = 8
        self.TOOLBAR_HEIGHT = self.BUTTON_HEIGHT + 2 * self.BUTTON_PADDING

        # Load icons
        self.icons = {}
        for btn in self.toolbar_buttons:
            try:
                self.icons[btn["key"]] = pygame.transform.smoothscale(
                    pygame.image.load(btn["icon"]), (self.BUTTON_WIDTH, self.BUTTON_HEIGHT)
                )
            except:
                print(f"Could not load icon: {btn['icon']}")

    def draw_toolbar(self):
        pygame.draw.rect(self.screen, (240, 240, 240), (0, 0, self.screen.get_width(), self.TOOLBAR_HEIGHT))
        x_offset = 10
        for button in self.toolbar_buttons:
            rect = pygame.Rect(x_offset, self.BUTTON_PADDING, self.BUTTON_WIDTH, self.BUTTON_HEIGHT)
            pygame.draw.rect(self.screen, (200, 200, 200), rect, border_radius=6)
            if button["key"] == self.mode:
                pygame.draw.rect(self.screen, (160, 160, 255), rect, 3, border_radius=6)
            icon = self.icons.get(button["key"])
            if icon:
                self.screen.blit(icon, rect.topleft)
            button["rect"] = rect
            x_offset += self.BUTTON_WIDTH + 5

    def handle_toolbar_click(self, pos):
        for button in self.toolbar_buttons:
            if "rect" in button and button["rect"].collidepoint(pos):
                return button["key"]
        return None

    def get_grid_step(self):
        ideal_grid_spacing = 500 / self.scale
        step = 10 ** math.floor(math.log10(ideal_grid_spacing))
        if ideal_grid_spacing / step < 2:
            step /= 5
        elif ideal_grid_spacing / step < 5:
            step /= 2
        return step

    def draw_grid(self):
        step = self.get_grid_step()
        x0, y0 = self.inverse_transform(0, self.screen_height)
        x1, y1 = self.inverse_transform(self.screen_width, 0)

        x = math.floor(x0 / step) * step
        while x <= x1:
            sx, _ = self.transform(x, 0)
            pygame.draw.line(self.screen, self.GRAY, (sx, self.TOOLBAR_HEIGHT), (sx, self.screen_height), width=2)
            if 0 <= sx <= self.screen_width:
                label = self.font.render(f"{x:.4g}", True, self.BLACK)
                self.screen.blit(label, (sx + 4, self.screen_height - 20))
            x += step

        y_start = min(y0, y1)
        y_end = max(y0, y1)
        y = math.floor(y_start / step) * step
        while y <= y_end:
            _, sy = self.transform(0, y)
            if sy > self.TOOLBAR_HEIGHT:
                pygame.draw.line(self.screen, self.GRAY, (0, sy), (self.screen_width, sy), width=2)
                label = self.font.render(f"{y:.4g}", True, self.BLACK)
                label_rect = label.get_rect()
                label_rect.midleft = (5, sy)
                self.screen.blit(label, label_rect)
            y += step

    def draw_axes(self):
        center_y = self.screen_height // 2 + self.offset_y
        center_x = self.screen_width // 2 + self.offset_x
        if center_y > self.TOOLBAR_HEIGHT:
            pygame.draw.line(self.screen, self.BLACK, (0, center_y), (self.screen_width, center_y), width=2)
        pygame.draw.line(self.screen, self.BLACK, (center_x, self.TOOLBAR_HEIGHT), (center_x, self.screen_height),width=2)

    def transform(self, x, y):
        return (int(self.screen_width // 2 + (x * self.scale) + self.offset_x), int(self.screen_height // 2 - (y * self.scale) + self.offset_y))

    def inverse_transform(self, px, py):
        x = (px - self.screen_width // 2 - self.offset_x) / self.scale
        y = -(py - self.screen_height // 2 - self.offset_y) / self.scale
        return x, y

    def draw_graph(self):
        for i in range(1, len(self.x_data)):
            x1, y1 = self.transform(self.x_data[i - 1], self.y_data[i - 1])
            x2, y2 = self.transform(self.x_data[i], self.y_data[i])
            pygame.draw.line(self.screen, self.BLUE, (x1, y1), (x2, y2), 2)

        if self.show_points:
            for i in range(len(self.x_data)):
                x, y = self.transform(self.x_data[i], self.y_data[i])
                pygame.draw.circle(self.screen, self.BLACK, (x, y), 3)
                if self.show_coordinates:
                    self.draw_tooltip(x, y, f"({self.x_data[i]:.2g}, {self.y_data[i]:.2g})")

        for (lx, ly, label) in self.labels:
            tx, ty = self.transform(lx, ly)
            self.draw_tooltip(tx, ty, label)

    def draw_tooltip(self, x, y, text):
        label = self.font.render(text, True, self.BLACK)
        self.screen.blit(label, (x + 5, y - 5))

    def add_point(self, x, y):
        self.x_data.append(x)
        self.y_data.append(y)

    def add_label(self, x, y, label):
        self.labels.append((x, y, label))

    def auto_scale_y(self, padding=0.1):
        if not self.y_data:
            return
        y_min = min(self.y_data)
        y_max = max(self.y_data)

        y_range = y_max - y_min
        if y_range == 0:
            y_range = 1

        y_min -= padding * y_range
        y_max += padding * y_range
        y_range = y_max - y_min

        self.scale = self.screen_height / y_range
        self.offset_y = int(self.scale * y_max - self.screen_height / 2)

        # Shift x=0 to be at 10% of screen width
        self.offset_x = int(self.screen_width * 0.1 - self.screen_width / 2)


    def run(self):
        running = True
        while running:
            self.screen.fill(self.WHITE)
            self.draw_toolbar()
            self.draw_grid()
            self.draw_axes()
            self.draw_graph()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_m:
                        self.mode = 'move'
                    elif event.key == pygame.K_z:
                        self.mode = 'zoom'
                    elif event.key == pygame.K_s:
                        pygame.image.save(self.screen, "graph_snapshot.png")
                    #elif event.key == pygame.K_a:
                    #    mx, my = pygame.mouse.get_pos()
                    #    x, y = self.inverse_transform(mx, my)
                    #    self.add_point(x, y)
                    #    self.add_label(x, y, f"P{len(self.x_data)}")
                    #elif event.key == pygame.K_c:
                    #    self.show_coordinates = not self.show_coordinates
                    elif event.key == pygame.K_r:
                        self.auto_scale_y()
                    elif event.key == pygame.K_p:
                        self.show_points = not self.show_points

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        if event.pos[1] <= self.TOOLBAR_HEIGHT:
                            key = self.handle_toolbar_click(event.pos)
                            if key:
                                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=ord(key)))
                        else:
                            self.mouse_start = pygame.mouse.get_pos()
                            if self.mode == 'move':
                                self.dragging = True
                            elif self.mode == 'zoom':
                                self.zoom_rect = pygame.Rect(self.mouse_start[0], self.mouse_start[1], 0, 0)
                    elif event.button == 4:
                        self.scale *= 1.1
                    elif event.button == 5:
                        self.scale /= 1.1

                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.dragging = False
                        if self.mode == 'zoom' and self.zoom_rect:
                            mx, my = pygame.mouse.get_pos()
                            zx, zy = self.zoom_rect.topleft
                            zw, zh = mx - zx, my - zy
                            if abs(zw) > 10 and abs(zh) > 10:
                                self.scale *= min(self.screen_width / abs(zw), self.screen_height / abs(zh))
                                self.offset_x -= (zx + zw / 2 - self.screen_width / 2)
                                self.offset_y -= (zy + zh / 2 - self.screen_height / 2)
                            self.zoom_rect = None

                elif event.type == pygame.MOUSEMOTION and self.dragging:
                    mx, my = pygame.mouse.get_pos()
                    dx = mx - self.mouse_start[0]
                    dy = my - self.mouse_start[1]
                    self.offset_x += dx
                    self.offset_y += dy
                    self.mouse_start = (mx, my)

            if self.zoom_rect:
                mx, my = pygame.mouse.get_pos()
                zx, zy = self.zoom_rect.topleft
                zw, zh = mx - zx, my - zy
                pygame.draw.rect(self.screen, self.BLACK, (zx, zy, zw, zh), 1)

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    filename = 'project_root/ui/patient_101.csv'
    second_last_column = []

    with open(filename, 'r') as file:
        reader = csv.reader(file)
        for row in reader:
            if row:
                try:
                    second_last_column.append(float(row[-2]))
                except:
                    pass

    x_vals = [i/100 for i in range(1, len(second_last_column))]
    graph = InteractiveGraph(x_data=x_vals, y_data=second_last_column)
    graph.auto_scale_y()
    graph.run()
