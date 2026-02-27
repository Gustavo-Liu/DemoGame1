import pygame
import game_data
from constants import SCREEN_W, SCREEN_H, BLACK, WHITE, GRAY


class GameOver:
    def __init__(self, manager):
        self.manager    = manager
        self._font_big  = pygame.font.Font(None, 72)
        self._font_med  = pygame.font.Font(None, 30)
        self._buttons   = [
            {"label": "TRY AGAIN", "rect": pygame.Rect(SCREEN_W//2 - 90, 220, 180, 42)},
            {"label": "MAIN MENU", "rect": pygame.Rect(SCREEN_W//2 - 90, 276, 180, 42)},
        ]

    def on_enter(self):
        pass

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self._buttons[0]["rect"].collidepoint(pos):
                # Retry — restore HP and go back to room 1
                game_data.current_hp    = game_data.max_hp
                game_data.active_buffs  = []
                game_data.shield_active = False
                from scenes.room1 import Room1
                self.manager.change(Room1(self.manager))
            elif self._buttons[1]["rect"].collidepoint(pos):
                game_data.reset()
                from scenes.main_menu import MainMenu
                self.manager.change(MainMenu(self.manager))

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill((20, 5, 5))
        title = self._font_big.render("YOU DIED", True, (230, 26, 26))
        surface.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 110))

        mx, my = pygame.mouse.get_pos()
        for btn in self._buttons:
            hov = btn["rect"].collidepoint(mx, my)
            pygame.draw.rect(surface, (100, 20, 20) if hov else (60, 10, 10),
                             btn["rect"], border_radius=6)
            pygame.draw.rect(surface, (180, 40, 40), btn["rect"], 2, border_radius=6)
            lbl = self._font_med.render(btn["label"], True, WHITE)
            surface.blit(lbl, (btn["rect"].centerx - lbl.get_width()  // 2,
                                btn["rect"].centery - lbl.get_height() // 2))
