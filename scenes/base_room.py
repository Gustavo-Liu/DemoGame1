import pygame
import game_data
from constants import (
    SCREEN_W, SCREEN_H, WALL_T, WHITE, GRAY,
    PLAY_LEFT, PLAY_TOP, PLAY_RIGHT, PLAY_BOTTOM,
)
from entities.player  import Player
from entities.weapons import StaffBall
from ui import hud


class Wall(pygame.sprite.Sprite):
    def __init__(self, rect, color, groups):
        super().__init__(groups)
        self.image = pygame.Surface((rect.w, rect.h))
        self.image.fill(color)
        self.rect  = rect


class Door(pygame.sprite.Sprite):
    OPEN_COLOR   = (26, 204, 51)
    CLOSED_COLOR = (102, 51, 0)

    def __init__(self, rect, groups):
        super().__init__(groups)
        self.rect  = rect
        self.open  = False
        self.image = pygame.Surface((rect.w, rect.h))
        self.image.fill(self.CLOSED_COLOR)

    def unlock(self):
        self.open = True
        self.image.fill(self.OPEN_COLOR)


class BaseRoom:
    LABEL     = "Room"
    NEXT_SCENE = None    # set by subclass
    BG_COLOR  = (26, 20, 13)
    WALL_COLOR= (64, 51, 38)
    FLOOR_COLOR=(38, 31, 20)

    def __init__(self, manager):
        self.manager = manager

        # Sprite groups
        self.all_sprites   = pygame.sprite.Group()
        self.wall_group    = pygame.sprite.Group()
        self.enemy_group   = pygame.sprite.Group()
        self.proj_group    = pygame.sprite.Group()   # player projectiles
        self.ebullet_group = pygame.sprite.Group()   # enemy projectiles
        self.pickup_group  = pygame.sprite.Group()

        self._build_walls()

        # Player
        self.player = Player((80, SCREEN_H // 2), self.all_sprites)
        self.player.proj_group  = self.proj_group
        self.player.enemy_group = self.enemy_group

        # Door (right side)
        door_rect = pygame.Rect(SCREEN_W - WALL_T - 4, SCREEN_H // 2 - 20, 8, 40)
        self.door = Door(door_rect, self.all_sprites)

        # Subclass populates enemies/items
        self._populate()

        self._dead  = False   # player died flag

    def _build_walls(self):
        wc = self.WALL_COLOR
        walls = [
            pygame.Rect(0,             0,              SCREEN_W,  WALL_T),   # top
            pygame.Rect(0,             SCREEN_H-WALL_T,SCREEN_W,  WALL_T),   # bottom
            pygame.Rect(0,             0,              WALL_T,    SCREEN_H),  # left
            pygame.Rect(SCREEN_W-WALL_T,0,             WALL_T,    SCREEN_H),  # right
        ]
        for r in walls:
            Wall(r, wc, (self.all_sprites, self.wall_group))

    def _populate(self):
        """Override in subclasses to spawn enemies and items."""
        pass

    def on_enter(self):
        pass

    # ── Events ─────────────────────────────────────────────────────────────
    def handle_event(self, event):
        self.player.handle_event(event)

    # ── Update ─────────────────────────────────────────────────────────────
    def update(self, dt):
        self.player.update(dt, self.wall_group.sprites())

        for enemy in list(self.enemy_group):
            enemy.update(dt, self.player)

        self.proj_group.update(dt)
        self.ebullet_group.update(dt)
        self.pickup_group.update(dt) if hasattr(self.pickup_group, 'update') else None

        self._handle_projectile_hits()
        self._handle_ebullet_hits()
        self._handle_pickups()
        self._check_door()
        self._check_player_dead()

    def _handle_projectile_hits(self):
        for proj in list(self.proj_group):
            hits = pygame.sprite.spritecollide(proj, self.enemy_group, False)
            for enemy in hits:
                if isinstance(proj, StaffBall):
                    proj.explode(self.enemy_group)
                    break
                else:
                    enemy.take_damage(proj.damage)
                    proj.kill()
                    break

    def _handle_ebullet_hits(self):
        for bullet in list(self.ebullet_group):
            if bullet.rect.colliderect(self.player.rect):
                self.player.take_damage(bullet.damage)
                bullet.kill()

    def _handle_pickups(self):
        for item in list(self.pickup_group):
            if item.rect.colliderect(self.player.rect):
                item.collect()

    def _check_door(self):
        if not self.door.open and len(self.enemy_group) == 0:
            self.door.unlock()
        if self.door.open and self.door.rect.colliderect(self.player.rect):
            self._go_next()

    def _go_next(self):
        if self.NEXT_SCENE is not None:
            self.manager.change(self.NEXT_SCENE(self.manager))
        else:
            from scenes.victory import Victory
            self.manager.change(Victory(self.manager))

    def _check_player_dead(self):
        if not self._dead and game_data.current_hp <= 0:
            self._dead = True
            from scenes.game_over import GameOver
            self.manager.change(GameOver(self.manager))

    # ── Draw ───────────────────────────────────────────────────────────────
    def draw(self, surface):
        surface.fill(self.BG_COLOR)
        # Floor
        pygame.draw.rect(surface, self.FLOOR_COLOR,
                         (WALL_T, WALL_T, SCREEN_W - WALL_T*2, SCREEN_H - WALL_T*2))
        # Sprites
        self.all_sprites.draw(surface)
        self.proj_group.draw(surface)
        self.ebullet_group.draw(surface)
        self.pickup_group.draw(surface)
        self.enemy_group.draw(surface)

        # Player on top + weapon
        surface.blit(self.player.image, self.player.rect)
        self.player.draw_weapon(surface)

        # Enemy HP bars
        for enemy in self.enemy_group:
            enemy.draw_hpbar(surface)

        # Door label
        font = pygame.font.Font(None, 16)
        lbl  = "EXIT" if self.NEXT_SCENE else "WIN"
        txt  = font.render(lbl, True, (200, 200, 200))
        surface.blit(txt, (self.door.rect.centerx - txt.get_width() // 2,
                            self.door.rect.bottom + 2))

        # HUD (drawn last — on top of everything)
        hud.draw(surface, self.LABEL)
