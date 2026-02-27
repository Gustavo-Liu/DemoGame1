import pygame
import game_data
from constants import SCREEN_W, SCREEN_H, BG_MENU, WHITE, GRAY, CLASSES


class ClassSelect:
    def __init__(self, manager):
        self.manager   = manager
        self._selected = "Warrior"
        self._names    = list(CLASSES.keys())
        self._font_big  = pygame.font.Font(None, 36)
        self._font_med  = pygame.font.Font(None, 24)
        self._font_small= pygame.font.Font(None, 19)

        # Class buttons (top row)
        btn_y = 100
        self._class_btns = {
            name: pygame.Rect(SCREEN_W // 2 - 150 + i * 110, btn_y, 100, 36)
            for i, name in enumerate(self._names)
        }
        self._confirm_rect = pygame.Rect(SCREEN_W // 2 - 90, 280, 180, 40)

    def on_enter(self):
        pass

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            for name, rect in self._class_btns.items():
                if rect.collidepoint(pos):
                    self._selected = name
            if self._confirm_rect.collidepoint(pos):
                game_data.setup_from_class(self._selected)
                from scenes.room1 import Room1
                self.manager.change(Room1(self.manager))

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill(BG_MENU)

        title = self._font_big.render("CHOOSE YOUR CLASS", True, WHITE)
        surface.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 50))

        mx, my = pygame.mouse.get_pos()

        # Class selection buttons
        for name, rect in self._class_btns.items():
            selected = (name == self._selected)
            hovered  = rect.collidepoint(mx, my)
            color    = CLASSES[name]["color"]
            bg       = (*[int(c * 0.5) for c in color], 255)
            border   = color if selected else (80, 80, 80)
            pygame.draw.rect(surface, bg[:3], rect, border_radius=5)
            pygame.draw.rect(surface, border, rect, 2, border_radius=5)
            lbl = self._font_med.render(name, True, WHITE)
            surface.blit(lbl, (rect.centerx - lbl.get_width() // 2,
                                rect.centery - lbl.get_height() // 2))

        # Selected class info panel
        data = CLASSES[self._selected]
        panel = pygame.Rect(SCREEN_W // 2 - 160, 150, 320, 110)
        pygame.draw.rect(surface, (20, 20, 40), panel, border_radius=6)
        pygame.draw.rect(surface, data["color"], panel, 2, border_radius=6)

        lines = [
            self._selected,
            data["desc"],
            f"HP: {data['max_hp']}   Speed: {int(data['speed'])}   Weapon: {data['weapon'].capitalize()}",
            f"Damage multiplier: {data['damage_mult']:.1f}x",
        ]
        fonts = [self._font_med, self._font_small, self._font_small, self._font_small]
        for i, (line, font) in enumerate(zip(lines, fonts)):
            color = data["color"] if i == 0 else GRAY
            txt   = font.render(line, True, color)
            surface.blit(txt, (panel.x + 12, panel.y + 10 + i * 22))

        # Confirm button
        hov = self._confirm_rect.collidepoint(mx, my)
        pygame.draw.rect(surface, (60, 120, 60) if hov else (30, 80, 30),
                         self._confirm_rect, border_radius=6)
        pygame.draw.rect(surface, (100, 200, 100), self._confirm_rect, 2, border_radius=6)
        lbl = self._font_med.render("START ADVENTURE", True, WHITE)
        surface.blit(lbl, (self._confirm_rect.centerx - lbl.get_width() // 2,
                            self._confirm_rect.centery - lbl.get_height() // 2))
