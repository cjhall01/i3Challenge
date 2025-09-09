import pygame
from typing import List


def draw_rounded_rect(surface, color, rect, radius, border_color=None, border_width=1):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border_color is not None and border_width > 0:
        pygame.draw.rect(surface, border_color, rect, width=border_width, border_radius=radius)


def wrap_text_lines(font: pygame.font.Font, text: str, max_width: int, max_lines: int = 2):
    """
    Word-wrap text into up to max_lines lines, returning a list of STRINGS.
    The caller renders with desired color.
    """
    words = str(text).split()
    lines = []
    current = ""

    for word in words:
        trial = (current + " " + word).strip() if current else word
        if font.size(trial)[0] <= max_width or current == "":
            current = trial
        else:
            lines.append(current)
            current = word
            if len(lines) == max_lines - 1:
                break

    if current and len(lines) < max_lines:
        lines.append(current)
    elif current:
        # Need to ellipsize the last line
        last = lines[-1]
        while font.size(last + " …")[0] > max_width and last:
            last = last[:-1]
        lines[-1] = (last + " …") if last else "…"

    return lines


class Button:
    def __init__(self, rect, text, on_click, style, fonts, font_key="lg"):
        self.rect = pygame.Rect(rect)
        self.text = str(text)
        self.on_click = on_click
        self.style = style
        self.font = fonts[font_key]
        self.hover = False

    def draw(self, surface):
        if self.hover:
            bg = self.style["ACCENT"]  # solid blue background
            fg = self.style["FG"]  # white text
        else:
            bg = self.style["BTN_BG"]  # white background
            fg = self.style["BTN_FG"]  # blue text

        draw_rounded_rect(surface, bg, self.rect, self.style["RADIUS"], self.style["BTN_BORDER"])
        text_surf = self.font.render(self.text, True, fg)
        surface.blit(text_surf, text_surf.get_rect(center=self.rect.center))

    def handle(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.on_click:
                self.on_click()


class AnswerButton(Button):
    def __init__(self, rect, text, on_click, style, fonts):
        super().__init__(rect, text, on_click, style, fonts, font_key="lg")
        self.selected = False

    def draw(self, surface):
        # Match menu button style
        if self.selected or self.hover:
            bg = self.style["ACCENT"]      # blue fill
            fg = self.style["FG"]          # white text
        else:
            bg = self.style["BTN_BG"]      # white fill
            fg = self.style["BTN_FG"]      # blue text

        draw_rounded_rect(surface, bg, self.rect, self.style["RADIUS"], self.style["BTN_BORDER"])

        max_text_width = int(self.rect.width * 0.9)
        lines = wrap_text_lines(self.font, self.text, max_text_width, max_lines=2)
        total_h = sum(self.font.size(line)[1] for line in lines)
        y = self.rect.y + (self.rect.height - total_h) // 2
        for line in lines:
            line_surf = self.font.render(line, True, fg)
            x = self.rect.x + (self.rect.width - line_surf.get_width()) // 2
            surface.blit(line_surf, (x, y))
            y += line_surf.get_height()

class TextInput:
    def __init__(self, rect, placeholder, fonts, style, kind="text"):
        self.rect = pygame.Rect(rect)
        self.placeholder = placeholder
        self.text = ""
        self.kind = kind
        self.font = fonts["md"]
        self.style = style
        self.focus = False

        self._caret_visible = True
        self._last_toggle = pygame.time.get_ticks()
#
#    def draw(self, surface):
#        draw_rounded_rect(surface, pygame.Color("white"), self.rect, self.style["RADIUS"], self.style["BTN_BORDER"])
#        val = self.text if self.text else self.placeholder
#        color = self.style["FG"] if self.text else pygame.Color(120, 120, 120)
#        surf = self.font.render(val, True, color)
#        surface.blit(surf, (self.rect.x + self.style["PADDING"], self.rect.y + (self.rect.height - surf.get_height()) // 2))
#
#    def handle(self, event):
#        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
#            self.focus = self.rect.collidepoint(event.pos)
#        if event.type == pygame.KEYDOWN and self.focus:
#            if event.key == pygame.K_BACKSPACE:
#                self.text = self.text[:-1]
#            elif event.key == pygame.K_RETURN:
#                pass
#            else:
#                ch = event.unicode
#                if ch and ch.isprintable():
#                    self.text += ch
#

    def draw(self, surface):
        # border highlight when focused
        border_col = self.style["ACCENT"] if self.focus else self.style["INPUT_BORDER"]
        draw_rounded_rect(surface, self.style["INPUT_BG"], self.rect, self.style["RADIUS"], border_col)

        # text
        pad = self.style["PADDING"]
        if self.text:
            color = self.style["INPUT_FG"]
            to_show = self.text
        else:
            color = self.style["INPUT_PH"]
            to_show = self.placeholder

        txt_surf = self.font.render(to_show, True, color)
        text_y = self.rect.y + (self.rect.height - txt_surf.get_height()) // 2
        text_x = self.rect.x + pad
        surface.blit(txt_surf, (text_x, text_y))

        # caret blink (only when focused and there's room)
        now = pygame.time.get_ticks()
        if now - self._last_toggle >= self.style["CARET_MS"]:
            self._caret_visible = not self._caret_visible
            self._last_toggle = now

        if self.focus and self._caret_visible:
            # measure current text width (use actual typed text, not placeholder)
            caret_text = self.text if self.text else ""
            caret_x = text_x + self.font.size(caret_text)[0] + 2
            caret_h = self.font.get_height()
            caret_y = text_y + (txt_surf.get_height() - caret_h) // 2
            pygame.draw.rect(surface, self.style["INPUT_FG"], (caret_x, caret_y, 2, caret_h))

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.focus = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN and self.focus:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                pass
            else:
                ch = event.unicode
                if ch and ch.isprintable():
                    self.text += ch
            # reset caret on typing
            self._caret_visible = True
            self._last_toggle = pygame.time.get_ticks()


class Keyboard:
    """
    Simple on-screen keyboard with A–Z, 0–9, @ . _ - space, backspace and clear.
    Call .draw() each frame and .handle(event, active_input) to pipe chars to a TextInput.
    """
    def __init__(self, center, style, fonts):
        self.style = style
        self.font = fonts["sm"]
        self.keys = []
        w = int(style["W"] * 0.8)
        key_h = int(style["H"] * 0.055)
        gap = style["GAP"]
        left = (style["W"] - w) // 2

        rows = [
            "Q W E R T Y U I O P",
            "A S D F G H J K L",
            "Z X C V B N M",
            "1 2 3 4 5 6 7 8 9 0",
            "@ . _ - SPACE BKSP CLEAR",
        ]

        y = center[1]
        for r in rows:
            labels = r.split()
            cols = len(labels)
            key_w = (w - (cols - 1) * gap) // cols
            x = left
            row_rects = []
            for label in labels:
                width = key_w
                if label == "SPACE":
                    width = key_w * 3 + gap * 2
                rect = pygame.Rect(x, y, width, key_h)
                row_rects.append((rect, label))
                x += width + gap
            self.keys.extend(row_rects)
            y += key_h + gap

    def draw(self, surface):
        for rect, label in self.keys:
            draw_rounded_rect(surface, pygame.Color("white"), rect, self.style["RADIUS"], self.style["BTN_BORDER"])
            t = label if label not in ("BKSP", "CLEAR") else {"BKSP": "⌫", "CLEAR": "Clear"}[label]
            ts = self.font.render(t, True, self.style["BTN_FG"])
            surface.blit(ts, ts.get_rect(center=rect.center))

    def handle(self, event, text_input: TextInput):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, label in self.keys:
                if rect.collidepoint(event.pos):
                    if label == "BKSP":
                        text_input.text = text_input.text[:-1]
                    elif label == "CLEAR":
                        text_input.text = ""
                    elif label == "SPACE":
                        text_input.text += " "
                    else:
                        text_input.text += label
