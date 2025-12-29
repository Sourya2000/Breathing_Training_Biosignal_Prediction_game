import pygame
import time

from config import *

# all created widgets (stuff you put on ui) goes here

# ---- TextInput class ----
class TextInput:
    def __init__(self, placeholder="", password=False):
        self.text = ""
        self.placeholder = placeholder
        self.active = False
        self.cursor_visible = True
        self.last_switch = time.time()
        self.rect = pygame.Rect(0, 0, 0, 0)
        self.is_password = password
        self.show_password = False
        self.toggle_rect = pygame.Rect(0, 0, 20, 20)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                pass
            else:
                self.text += event.unicode

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.toggle_rect.collidepoint(event.pos):
                self.show_password = not self.show_password
            else:
                self.active = self.rect.collidepoint(event.pos)

    def update(self):
        if self.active:
            if time.time() - self.last_switch > 0.5:
                self.cursor_visible = not self.cursor_visible
                self.last_switch = time.time()
        else:
            self.cursor_visible = False

    def draw(self, surface, rect, font):
        self.rect = rect
        pygame.draw.line(surface, LIGHT_BLUE if self.active else GRAY,
                         (rect.left, rect.bottom), (rect.right, rect.bottom), 2)

        display_text = self.text if self.text or self.active else self.placeholder
        if self.is_password and not self.show_password and self.text:
            display_text = "•" * len(self.text)

        color = BLACK if self.text or self.active else GRAY
        rendered = font.render(display_text, True, color)
        surface.blit(rendered, (rect.x, rect.y))

        if self.active and self.cursor_visible:
            cursor_x = rect.x + rendered.get_width() + 5
            cursor_y = rect.y
            cursor_height = rendered.get_height()
            pygame.draw.line(surface, BLACK, (cursor_x, cursor_y), (cursor_x, cursor_y + cursor_height), 2)

        # Show/Hide password icon
        if self.is_password:
            self.toggle_rect = pygame.Rect(rect.right + 10, rect.y, 20, 20)
            label = "👁" if self.show_password else "👁‍🗨"
            icon = font.render(label, True, GRAY)
            surface.blit(icon, self.toggle_rect)

import pygame

class Button:
    def __init__(self, text, center, font, normal_color, hover_color,
                 bg_color=None, hover_bg=None, rounded=False,
                 width=None, height=None, image_path=None):
        self.text = text
        self.center = center
        self.font = font
        self.normal_color = normal_color
        self.hover_color = hover_color
        self.bg_color = bg_color
        self.hover_bg = hover_bg
        self.rounded = rounded
        self.width = width
        self.height = height
        self.is_hover = False
        self.rect = None
        self.image_path = image_path
        self.image = None

        if image_path:
            try:
                self.image = pygame.image.load(image_path).convert_alpha()
                img_rect = self.image.get_rect()
                if self.width is None:
                    self.width = img_rect.width
                if self.height is None:
                    self.height = img_rect.height
                self.image = pygame.transform.smoothscale(self.image, (self.width, self.height))
            except Exception as e:
                print(f"Failed to load button image '{image_path}': {e}")
                self.image = None

    def draw(self, surface):
        if self.image:
            # Image-only button
            self.rect = pygame.Rect(0, 0, self.width, self.height)
            self.rect.center = self.center
            surface.blit(self.image, self.rect.topleft)
        else:
            # Text/button background mode
            text_surface = self.font.render(self.text, True, self.hover_color if self.is_hover else self.normal_color)
            text_rect = text_surface.get_rect()

            btn_width = self.width if self.width is not None else text_rect.width + 120
            btn_height = self.height if self.height is not None else text_rect.height + 20

            self.rect = pygame.Rect(0, 0, btn_width, btn_height)
            self.rect.center = self.center

            if self.bg_color:
                bg_color = self.hover_bg if self.is_hover else self.bg_color
                pygame.draw.rect(surface, bg_color, self.rect, border_radius=10 if self.rounded else 0)

            # Draw text
            text_rect = text_surface.get_rect(center=self.rect.center)
            surface.blit(text_surface, text_rect)

    def update_hover(self, mouse_pos):
        self.is_hover = self.rect and self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and self.is_hover


# ---- Gender Checkboxes ----
class Checkbox:
    def __init__(self, label, checked=False):
        self.label = label
        self.checked = checked
        self.rect = pygame.Rect(0, 0, 20, 20)
        self.label_surface = FONT_SMALL.render(label, True, GRAY)

    def draw(self, surface, pos):
        self.rect.topleft = pos
        pygame.draw.rect(surface, GRAY, self.rect, 2)
        if self.checked:
            topleft = (self.rect.topleft[0], self.rect.topleft[1])
            bottomright = (self.rect.bottomright[0] - 2, self.rect.bottomright[1] - 1)
            topright = (self.rect.topright[0] - 2, self.rect.topright[1] + 1)
            bottomleft = (self.rect.bottomleft[0], self.rect.bottomleft[1] - 1)
            pygame.draw.line(surface, BLACK, topleft, bottomright, 2)
            pygame.draw.line(surface, BLACK, topright, bottomleft, 2)
        surface.blit(self.label_surface, (self.rect.right + 5, self.rect.y + 2))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

class DropDown:
    def __init__(self, options, selected_index=0):
        self.options = options
        self.selected_index = selected_index
        self.expanded = False
        self.rect = pygame.Rect(0, 0, 200, 30)
        self.option_rects = []
        self.scroll_offset = 0
        self.max_visible = 5
        self.arrow_down = pygame.font.SysFont(None, 20).render("▼", True, GRAY)
        self.arrow_up = pygame.font.SysFont(None, 20).render("▲", True, GRAY)

    def draw(self, surface, pos, font):
        self.rect.topleft = pos
        border_radius = 6
        pygame.draw.rect(surface, WHITE, self.rect, border_radius=border_radius)
        pygame.draw.rect(surface, GRAY, self.rect, width=2, border_radius=border_radius)

        if self.options and 0 <= self.selected_index < len(self.options):
            selected_text = font.render(self.options[self.selected_index], True, BLACK)
        else:
            selected_text = font.render("No options", True, RED)

        text_rect = selected_text.get_rect()
        surface.blit(selected_text, (self.rect.x + 8, self.rect.centery - text_rect.height // 2))
        surface.blit((self.arrow_down if not self.expanded else self.arrow_up),
                     (self.rect.right - 20, self.rect.centery - self.arrow_down.get_height() // 2))

        if self.expanded:
            self.option_rects = []
            start_index = self.scroll_offset
            end_index = min(start_index + self.max_visible, len(self.options))
            visible_options = self.options[start_index:end_index]
            for i, option in enumerate(visible_options):
                r = pygame.Rect(self.rect.x, self.rect.y + (i + 1) * self.rect.height, self.rect.width, self.rect.height)
                bg_color = LIGHT_BLUE if self.selected_index == start_index + i else WHITE
                pygame.draw.rect(surface, bg_color, r, border_radius=border_radius)
                pygame.draw.rect(surface, GRAY, r, width=1, border_radius=border_radius)
                text_surface = font.render(option, True, BLACK)
                text_rect = text_surface.get_rect()
                surface.blit(text_surface, (r.x + 8, r.centery - text_rect.height // 2))
                self.option_rects.append((r, start_index + i))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.expanded = not self.expanded
            elif self.expanded:
                for r, i in self.option_rects:
                    if r.collidepoint(event.pos):
                        self.selected_index = i
                        self.expanded = False
                        break
                else:
                    self.expanded = False

        if self.expanded and event.type == pygame.MOUSEWHEEL:
            if event.y < 0 and self.scroll_offset < len(self.options) - self.max_visible:
                self.scroll_offset += 1
            elif event.y > 0 and self.scroll_offset > 0:
                self.scroll_offset -= 1

    def get_selected(self):
        if self.options and 0 <= self.selected_index < len(self.options):
            return self.options[self.selected_index]
        return None

class TextOutput:
    def __init__(self, max_lines=15):
        self.lines = []
        self.max_lines = max_lines
        self.rect = pygame.Rect(0, 0, 0, 0)

    def add_line(self, text):
        # Remove null characters to prevent ValueError
        sanitized_text = text.replace('\x00', '')
        self.lines.append(sanitized_text)
        if len(self.lines) > self.max_lines:
            self.lines.pop(0)

    def draw(self, surface, rect, font):
        self.rect = rect
        pygame.draw.rect(surface, WHITE, rect)
        pygame.draw.rect(surface, GRAY, rect, 2)
        line_height = font.get_height() + 2
        for i, line in enumerate(self.lines):
            rendered = font.render(line, True, BLACK)
            surface.blit(rendered, (rect.x + 5, rect.y + 5 + i * line_height))

class BlurredInput:
    def __init__(self, placeholder="", password=False):
        self.inner = TextInput(placeholder, password=password)
        self.bg_alpha = 120
        self.radius = 14

    def handle_event(self, event):
        self.inner.handle_event(event)

    def update(self):
        self.inner.update()

    def draw(self, surface, rect, font):
        # Glass-style background
        glass_surf = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(glass_surf, (255, 255, 255, self.bg_alpha),
                         glass_surf.get_rect(), border_radius=self.radius)

        # Optional subtle gradient for "depth"
        for y in range(rect.h):
            a = int(self.bg_alpha * (1 - y / rect.h) * 0.5)
            pygame.draw.line(glass_surf, (255, 255, 255, a), (0, y), (rect.w, y))

        surface.blit(glass_surf, rect.topleft)
        # Border
        pygame.draw.rect(surface, (255, 255, 255, 180), rect, 1, border_radius=self.radius)

        # Inner text rendering
        inner_rect = rect.inflate(-12, -8)
        self.inner.draw(surface, inner_rect, font)


class BlurredButton:
    def __init__(self, text, center, font, width=None, height=None):
        self.text = text
        self.center = center
        self.font = font
        self.width = width or 200
        self.height = height or 45
        self.is_hover = False
        self.radius = 14
        self.bg_alpha = 120
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.rect.center = self.center

    def update_hover(self, mouse_pos):
        self.is_hover = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and self.is_hover

    def draw(self, surface):
        glass_surf = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        color = (255, 255, 255, self.bg_alpha + (30 if self.is_hover else 0))
        pygame.draw.rect(glass_surf, color, glass_surf.get_rect(), border_radius=self.radius)
        for y in range(self.rect.h):
            a = int(self.bg_alpha * (1 - y / self.rect.h) * 0.5)
            pygame.draw.line(glass_surf, (255, 255, 255, a), (0, y), (self.rect.w, y))
        surface.blit(glass_surf, self.rect.topleft)
        pygame.draw.rect(surface, (255, 255, 255, 180), self.rect, 1, border_radius=self.radius)

        text_surf = self.font.render(self.text, True, (0, 50, 70))
        surface.blit(text_surf, text_surf.get_rect(center=self.rect.center))
