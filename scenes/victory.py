import pygame
import game_data
from constants import SCREEN_W, SCREEN_H, WHITE, GRAY


class Victory:
    def __init__(self, manager):
        self.manager   = manager
        self._font_big  = pygame.font.Font(None, 80)
        self._font_med  = pygame.font.Font(None, 26)
        self._font_small= pygame.font.Font(None, 20)
        self._btn_rect  = pygame.Rect(SCREEN_W // 2 - 90, 270, 180, 42)

    def on_enter(self):
        pass

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._btn_rect.collidepoint(event.pos):
                game_data.reset()
                from scenes.main_menu import MainMenu
                self.manager.change(MainMenu(self.manager))

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill((5, 20, 5))
        title = self._font_big.render("VICTORY!", True, (51, 255, 77))
        surface.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 80))

        sub = self._font_med.render("The boss is slain. Your legend is written.", True, GRAY)
        surface.blit(sub, (SCREEN_W // 2 - sub.get_width() // 2, 180))

        mx, my = pygame.mouse.get_pos()
        hov = self._btn_rect.collidepoint(mx, my)
        pygame.draw.rect(surface, (20, 80, 20) if hov else (10, 50, 10),
                         self._btn_rect, border_radius=6)
        pygame.draw.rect(surface, (60, 180, 60), self._btn_rect, 2, border_radius=6)
        lbl = self._font_med.render("MAIN MENU", True, WHITE)
        surface.blit(lbl, (self._btn_rect.centerx - lbl.get_width()  // 2,
                            self._btn_rect.centery - lbl.get_height() // 2))
