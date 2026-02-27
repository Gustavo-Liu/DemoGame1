import pygame
import game_data
from constants import SCREEN_W, SCREEN_H, BG_MENU, WHITE, GRAY


class MainMenu:
    def __init__(self, manager):
        self.manager = manager
        self._font_big  = pygame.font.Font(None, 48)
        self._font_med  = pygame.font.Font(None, 28)
        self._font_small= pygame.font.Font(None, 20)
        self._buttons   = [
            {"label": "PLAY",   "rect": pygame.Rect(SCREEN_W//2 - 80, 200, 160, 40)},
            {"label": "QUIT",   "rect": pygame.Rect(SCREEN_W//2 - 80, 256, 160, 40)},
        ]

    def on_enter(self):
        game_data.reset()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self._buttons[0]["rect"].collidepoint(pos):
                from scenes.class_select import ClassSelect
                self.manager.change(ClassSelect(self.manager))
            elif self._buttons[1]["rect"].collidepoint(pos):
                pygame.event.post(pygame.event.Event(pygame.QUIT))

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill(BG_MENU)

        title = self._font_big.render("PIXEL ACTION GAME", True, WHITE)
        surface.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 80))

        sub = self._font_small.render(
            "WASD / Arrow keys: move   Z / LMB: attack   Space: dash", True, GRAY)
        surface.blit(sub, (SCREEN_W // 2 - sub.get_width() // 2, 145))

        mx, my = pygame.mouse.get_pos()
        for btn in self._buttons:
            hovered = btn["rect"].collidepoint(mx, my)
            color   = (80, 80, 120) if hovered else (40, 40, 70)
            pygame.draw.rect(surface, color, btn["rect"], border_radius=6)
            pygame.draw.rect(surface, (120, 120, 180), btn["rect"], 2, border_radius=6)
            lbl = self._font_med.render(btn["label"], True, WHITE)
            surface.blit(lbl, (
                btn["rect"].centerx - lbl.get_width()  // 2,
                btn["rect"].centery - lbl.get_height() // 2,
            ))
