import pygame
import sys
import math
import csv
import ast
import numpy as np
from typing import List, Tuple, Optional, Callable

# -------------------- data loading --------------------

def _clean_numeric(arr: List[float]) -> np.ndarray:
    a = np.array(arr, dtype=float)
    a = a[np.isfinite(a)]
    return a

def load_flow_from_file(path: str) -> np.ndarray:
    """
    Supports:
      - Python-list style:  ['0.28\\r\\n','0.35\\r\\n',...]
      - CSV/lines: takes last numeric per row, or single value per line
    """
    with open(path, "r") as f:
        text = f.read().strip()

    # Try list representation
    try:
        data_list = ast.literal_eval(text)
        return _clean_numeric([float(x.strip()) for x in data_list])
    except Exception:
        pass

    # Try CSV (last numeric per row)
    rows = []
    try:
        for row in csv.reader(text.splitlines()):
            if not row:
                continue
            for cell in reversed(row):
                try:
                    rows.append(float(cell.strip()))
                    break
                except Exception:
                    continue
        if rows:
            return _clean_numeric(rows)
    except Exception:
        pass

    # Fallback: one value per line
    vals = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        try:
            vals.append(float(s))
        except Exception:
            pass
    return _clean_numeric(vals)

# -------------------- a self-contained “pane graph” --------------------

class PaneGraph:
    """
    A graph that draws INSIDE a given rect on the parent window.
    Move (drag) and zoom (wheel) are always active. Shift=zoom X, Ctrl=zoom Y.
    'R' auto-scales both axes with small margins.
    """

    def __init__(self, rect: pygame.Rect, title: str):
        self.rect = rect
        self.title = title

        # data (set by caller)
        self.x_data: List[float] = []
        self.y_data: List[float] = []
        self.y2_data: Optional[List[float]] = None  # optional second curve (red)
        self.labels: List[Tuple[float, float, str]] = []

        # view state
        self.offset_x = 0
        self.offset_y = 0
        self.scale_x = 1.0
        self.scale_y = 1.0
        self.dragging = False
        self.mouse_start: Optional[Tuple[int, int]] = None

        self.show_coordinates = True
        self.show_points = False

        # colors
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.BLUE = (31, 119, 180)
        self.RED = (214, 39, 40)
        self.GRAY = (220, 220, 220)

        # toolbar config (per pane)
        self.BUTTON_WIDTH = 34
        self.BUTTON_HEIGHT = 34
        self.BUTTON_PADDING = 6
        self.TOOLBAR_HEIGHT = self.BUTTON_HEIGHT + 2 * self.BUTTON_PADDING
        # Only R, S, P buttons now
        self.toolbar_buttons = [
            {"label": "R", "tooltip": "Reset / Auto-Scale", "key": "r"},
            {"label": "S", "tooltip": "Save PNG",           "key": "s"},
            {"label": "P", "tooltip": "Toggle Points",      "key": "p"},
        ]

    # ---------- hit-testing ----------
    def contains(self, pos: Tuple[int, int]) -> bool:
        return self.rect.collidepoint(pos)

    # ---------- coordinate transforms (pane-local) ----------
    def transform(self, x: float, y: float) -> Tuple[int, int]:
        w, h = self.rect.w, self.rect.h
        cx = self.rect.x + w // 2
        cy = self.rect.y + self.TOOLBAR_HEIGHT + (h - self.TOOLBAR_HEIGHT) // 2
        px = int(cx + x * self.scale_x + self.offset_x)
        py = int(cy - y * self.scale_y + self.offset_y)
        return px, py

    def inverse_transform(self, px: int, py: int) -> Tuple[float, float]:
        w, h = self.rect.w, self.rect.h
        cx = self.rect.x + w // 2
        cy = self.rect.y + self.TOOLBAR_HEIGHT + (h - self.TOOLBAR_HEIGHT) // 2
        x = (px - cx - self.offset_x) / self.scale_x
        y = -(py - cy - self.offset_y) / self.scale_y
        return x, y

    # ---------- drawing ----------
    def draw_toolbar(self, surf: pygame.Surface, font: pygame.font.Font):
        pygame.draw.rect(surf, (240, 240, 240),
                         (self.rect.x, self.rect.y, self.rect.w, self.TOOLBAR_HEIGHT))
        title_img = font.render(self.title, True, self.BLACK)
        surf.blit(title_img, (self.rect.x + 8, self.rect.y + 6))

        # small hint
        hint = font.render("Drag to move • Wheel to zoom (Shift=X, Ctrl=Y)", True, (60,60,60))
        surf.blit(hint, (self.rect.x + 8, self.rect.y + 22))

        # buttons (right-aligned)
        x = self.rect.right - (self.BUTTON_WIDTH + 6) * len(self.toolbar_buttons) - 6
        for b in self.toolbar_buttons:
            r = pygame.Rect(x, self.rect.y + self.BUTTON_PADDING, self.BUTTON_WIDTH, self.BUTTON_HEIGHT)
            pygame.draw.rect(surf, (200, 200, 200), r, border_radius=6)
            label_img = font.render(b["label"], True, self.BLACK)
            surf.blit(label_img, label_img.get_rect(center=r.center).topleft)
            b["rect"] = r
            x += self.BUTTON_WIDTH + 6

    def handle_toolbar_click(self, pos: Tuple[int, int]) -> Optional[str]:
        for b in self.toolbar_buttons:
            if "rect" in b and b["rect"].collidepoint(pos):
                return b["key"]
        return None

    def _grid_step(self, scale_val: float) -> float:
        ideal_grid = 500 / max(scale_val, 1e-12)
        step = 10 ** math.floor(math.log10(ideal_grid))
        if ideal_grid / step < 2:   step /= 5
        elif ideal_grid / step < 5: step /= 2
        return step

    def draw_grid(self, surf: pygame.Surface, font: pygame.font.Font):
        step_x = self._grid_step(self.scale_x)
        step_y = self._grid_step(self.scale_y)

        plot_top = self.rect.y + self.TOOLBAR_HEIGHT
        plot_bottom = self.rect.bottom
        plot_left = self.rect.left
        plot_right = self.rect.right

        x0, y0 = self.inverse_transform(plot_left, plot_bottom)
        x1, y1 = self.inverse_transform(plot_right, plot_top)

        # verticals
        x = math.floor(x0 / step_x) * step_x
        while x <= x1:
            sx, _ = self.transform(x, 0)
            pygame.draw.line(surf, self.GRAY, (sx, plot_top), (sx, plot_bottom), width=2)
            if plot_left <= sx <= plot_right:
                surf.blit(font.render(f"{x:.4g}", True, self.BLACK), (sx + 4, plot_bottom - 18))
            x += step_x

        # horizontals
        y_start = min(y0, y1)
        y_end   = max(y0, y1)
        y = math.floor(y_start / step_y) * step_y
        while y <= y_end:
            _, sy = self.transform(0, y)
            if sy > plot_top:
                pygame.draw.line(surf, self.GRAY, (plot_left, sy), (plot_right, sy), width=2)
                lab = font.render(f"{y:.4g}", True, self.BLACK)
                surf.blit(lab, lab.get_rect(midleft=(plot_left + 5, sy)))
            y += step_y

    def draw_curves(self, surf: pygame.Surface, font: pygame.font.Font):
        # y_data (blue)
        for i in range(1, len(self.x_data)):
            x1, y1 = self.transform(self.x_data[i - 1], self.y_data[i - 1])
            x2, y2 = self.transform(self.x_data[i],     self.y_data[i])
            pygame.draw.line(surf, self.BLUE, (x1, y1), (x2, y2), 2)

        # optional y2_data (red)
        if self.y2_data is not None:
            for i in range(1, len(self.x_data)):
                x1, y1 = self.transform(self.x_data[i - 1], self.y2_data[i - 1])
                x2, y2 = self.transform(self.x_data[i],     self.y2_data[i])
                pygame.draw.line(surf, self.RED, (x1, y1), (x2, y2), 2)

        if self.show_points:
            for i in range(len(self.x_data)):
                x, y = self.transform(self.x_data[i], self.y_data[i])
                pygame.draw.circle(surf, self.BLACK, (x, y), 3)
                if self.show_coordinates:
                    tip = font.render(f"({self.x_data[i]:.2g},{self.y_data[i]:.2g})", True, self.BLACK)
                    surf.blit(tip, (x + 5, y - 5))

        for (lx, ly, label) in self.labels:
            tx, ty = self.transform(lx, ly)
            surf.blit(font.render(label, True, self.BLACK), (tx + 5, ty - 5))

    # ---------- auto-scale BOTH axes with margins ----------
    def auto_scale_xy(self, margin_frac: float = 0.08):
        """
        Fit x,y (and y2 if present) into pane with small margins on all sides.
        Start ~left, end ~right; top/bottom padded.
        """
        if not self.x_data or not self.y_data:
            return

        x_min = min(self.x_data); x_max = max(self.x_data)
        if x_max - x_min <= 1e-12:
            x_max = x_min + 1.0  # avoid zero-width

        y_min = float(min(self.y_data)); y_max = float(max(self.y_data))
        if self.y2_data is not None and len(self.y2_data) == len(self.y_data):
            y_min = min(y_min, float(min(self.y2_data)))
            y_max = max(y_max, float(max(self.y2_data)))
        if y_max - y_min <= 1e-12:
            y_max = y_min + 1.0  # avoid zero-height

        # inner plot size (exclude toolbar)
        w = self.rect.w
        h = self.rect.h - self.TOOLBAR_HEIGHT
        if w < 10 or h < 10:
            return

        pad_x = int(w * margin_frac)
        pad_y = int(h * margin_frac)

        # scales
        self.scale_x = (w - 2*pad_x) / (x_max - x_min)
        self.scale_y = (h - 2*pad_y) / (y_max - y_min)

        # offsets to pin x_min -> left+pad, x_max -> right-pad
        cx = self.rect.x + w // 2
        cy = self.rect.y + self.TOOLBAR_HEIGHT + h // 2
        self.offset_x = (self.rect.x + pad_x) - (cx + x_min * self.scale_x)
        # for y: y_max maps to top+pad; remember inverted y
        self.offset_y = (self.rect.y + self.TOOLBAR_HEIGHT + pad_y) - (cy - y_max * self.scale_y)

    def save_png(self, surf: pygame.Surface, filename: str):
        sub = surf.subsurface(self.rect).copy()
        pygame.image.save(sub, filename)

    # -------------- event handling (pane-local) --------------
    def handle_event(self, event: pygame.event.Event, surf: pygame.Surface, font: pygame.font.Font):
        """Return True if the event was consumed by this pane."""
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
            if not self.contains(event.pos):
                return False

        # Modifiers for axis-only zoom
        mods = pygame.key.get_mods()
        shift = bool(mods & pygame.KMOD_SHIFT)
        ctrl  = bool(mods & pygame.KMOD_CTRL)

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                # toolbar click?
                if self.rect.y <= event.pos[1] <= self.rect.y + self.TOOLBAR_HEIGHT:
                    key = self.handle_toolbar_click(event.pos)
                    if key:
                        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=ord(key)))
                        return True
                # start drag (move)
                self.mouse_start = event.pos
                self.dragging = True
                return True
            elif event.button in (4, 5):  # wheel
                zoom_k = 1.1 if event.button == 4 else (1/1.1)
                mx, my = event.pos
                # zoom about mouse position: keep cursor-anchored point fixed
                x0, y0 = self.inverse_transform(mx, my)
                if not ctrl:  # X zoom unless Ctrl-only
                    self.scale_x *= zoom_k
                    # adjust offset_x so x0 stays under mouse
                    w = self.rect.w; cx = self.rect.x + w // 2
                    self.offset_x = mx - (cx + x0 * self.scale_x)
                if not shift:  # Y zoom unless Shift-only? We want Shift=X-only, Ctrl=Y-only
                    # Implement Shift=X-only, Ctrl=Y-only correctly:
                    # If Shift: only X (skip Y). If Ctrl: only Y (skip X). No mods: both.
                    pass
                # Correct logic:
                if shift and not ctrl:
                    # X only already handled; do nothing to Y
                    pass
                elif ctrl and not shift:
                    # Y only
                    self.scale_y *= zoom_k
                    h = self.rect.h - self.TOOLBAR_HEIGHT
                    cy = self.rect.y + self.TOOLBAR_HEIGHT + h // 2
                    self.offset_y = my - (cy - y0 * self.scale_y)
                elif not shift and not ctrl:
                    # both (X already done; now Y)
                    self.scale_y *= zoom_k
                    h = self.rect.h - self.TOOLBAR_HEIGHT
                    cy = self.rect.y + self.TOOLBAR_HEIGHT + h // 2
                    self.offset_y = my - (cy - y0 * self.scale_y)
                return True

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.dragging = False
                return True

        elif event.type == pygame.MOUSEMOTION and self.dragging:
            mx, my = event.pos
            dx = mx - self.mouse_start[0]
            dy = my - self.mouse_start[1]
            self.offset_x += dx
            self.offset_y += dy
            self.mouse_start = (mx, my)
            return True

        elif event.type == pygame.KEYDOWN:
            mx, my = pygame.mouse.get_pos()
            if not self.contains((mx, my)):
                return False
            if event.key == pygame.K_s:
                self.save_png(surf, f"{self.title.replace(' ','_').lower()}.png")
                return True
            elif event.key == pygame.K_r:
                self.auto_scale_xy()
                return True
            elif event.key == pygame.K_p:
                self.show_points = not self.show_points
                return True

        return False

    def draw(self, surf: pygame.Surface, font: pygame.font.Font):
        pygame.draw.rect(surf, self.WHITE, self.rect)
        self.draw_toolbar(surf, font)
        self.draw_grid(surf, font)

        # axes lines
        center_y = self.rect.y + self.TOOLBAR_HEIGHT + (self.rect.h - self.TOOLBAR_HEIGHT) // 2 + self.offset_y
        center_x = self.rect.x + self.rect.w // 2 + self.offset_x
        plot_top = self.rect.y + self.TOOLBAR_HEIGHT
        if center_y > plot_top:
            pygame.draw.line(surf, self.BLACK, (self.rect.x, center_y), (self.rect.right, center_y), width=2)
        pygame.draw.line(surf, self.BLACK, (center_x, plot_top), (center_x, self.rect.bottom), width=2)

        self.draw_curves(surf, font)



# -------------------- window that hosts TWO PaneGraphs --------------------

class TwoGraphWindow:
    def __init__(self, flow: np.ndarray, dt: float = 0.01):
        pygame.init()
        self.screen = pygame.display.set_mode((1200, 650), pygame.RESIZABLE)
        pygame.display.set_caption("Interactive Graphs")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 18)

        # data prep
        flow = np.asarray(flow, dtype=float)# + float(flow_offset)
        t = np.arange(flow.size) * dt
        volume = np.cumsum(flow * dt)
        volume0 = volume - volume[0]

        # layout
        self.back_button = pygame.Rect(10, 10, 90, 30)

        # panes (left/right)
        self.left_pane, self.right_pane = self._compute_panes()

        # Left pane: time vs flow(volume)
        self.g_left = PaneGraph(self.left_pane, "Flow & Volume vs Time")
        self.g_left.x_data = t.tolist()
        self.g_left.y_data = flow.tolist()           # blue
        self.g_left.y2_data = volume.tolist()        # red
        self.g_left.auto_scale_xy()                  # <-- auto-fit on open

        # Right pane: flow-volume loop
        self.g_right = PaneGraph(self.right_pane, "Flow–Volume Curve")
        self.g_right.x_data = volume0.tolist()
        self.g_right.y_data = flow.tolist()          # blue only
        self.g_right.auto_scale_xy()                 # <-- auto-fit on open

    def _compute_panes(self) -> Tuple[pygame.Rect, pygame.Rect]:
        w, h = self.screen.get_size()
        outer_margin = 16
        gutter = 28
        top = 50

        plot_h = h - top - outer_margin
        plot_w = (w - 2*outer_margin - gutter) // 2

        left  = pygame.Rect(outer_margin, top, plot_w, plot_h)
        right = pygame.Rect(outer_margin + plot_w + gutter, top, plot_w, plot_h)
        return left, right

    def run(self, on_back: Callable[[], None] = lambda: None):
        running = True
        while running:
            self.screen.fill((250, 250, 250))

            # global back button
            pygame.draw.rect(self.screen, (220, 220, 220), self.back_button, border_radius=6)
            self.screen.blit(self.font.render("Back", True, (0, 0, 0)),
                             (self.back_button.x + 20, self.back_button.y + 6))

            # recompute pane rects on resize
            self.left_pane, self.right_pane = self._compute_panes()
            self.g_left.rect = self.left_pane
            self.g_right.rect = self.right_pane

            # draw panes with clipping so they can't paint outside their rects
            self.screen.set_clip(self.left_pane)
            self.g_left.draw(self.screen, self.font)
            self.screen.set_clip(None)

            self.screen.set_clip(self.right_pane)
            self.g_right.draw(self.screen, self.font)
            self.screen.set_clip(None)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.VIDEORESIZE:
                    self.screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1 and self.back_button.collidepoint(event.pos):
                        running = False
                        on_back()
                        break

                # Route event to the pane under the mouse. Each pane only handles
                # events if the mouse is inside it.
                consumed = self.g_left.handle_event(event, self.screen, self.font)
                if not consumed:
                    self.g_right.handle_event(event, self.screen, self.font)

            pygame.display.flip()
            self.clock.tick(60)


        

# --------------- entry point from the landing page ---------------

def run_graph_view(path: str, on_back=lambda: None, dt: float = 0.01):
    flow = load_flow_from_file(path)
    if flow.size == 0:
        print("No numeric data found in file.")
        return
    TwoGraphWindow(flow, dt=dt).run(on_back=on_back)
