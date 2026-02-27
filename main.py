import pygame
from constants import SCREEN_W, SCREEN_H, FPS, TITLE
from scenes.scene_manager import SceneManager
from scenes.main_menu     import MainMenu


def main():
    pygame.init()
    screen  = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    pygame.display.set_caption(TITLE)
    clock   = pygame.time.Clock()

    manager = SceneManager()
    manager.change(MainMenu(manager))
    manager.apply_pending()

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            else:
                if manager.current:
                    manager.current.handle_event(event)

        if manager.current:
            manager.current.update(dt)
            manager.current.draw(screen)

        pygame.display.flip()
        manager.apply_pending()

    pygame.quit()


if __name__ == "__main__":
    main()
