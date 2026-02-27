import pygame
from constants import BG_BOSS, WALL_BOSS, FLOOR_BOSS, SCREEN_W, SCREEN_H
from scenes.base_room import BaseRoom
from entities.boss    import Boss
from entities.pickup  import PickupItem
from ui import hud


class BossRoom(BaseRoom):
    LABEL       = "BOSS CHAMBER"
    NEXT_SCENE  = None    # victory
    BG_COLOR    = BG_BOSS
    WALL_COLOR  = WALL_BOSS
    FLOOR_COLOR = FLOOR_BOSS

    def _populate(self):
        self.boss = Boss(
            (480, SCREEN_H // 2),
            (self.all_sprites, self.enemy_group),
            self.ebullet_group,
            self.pickup_group,
        )
        self.boss._enemy_group_ref = (self.all_sprites, self.enemy_group)

        PickupItem((200, 110), "health_potion", (self.all_sprites, self.pickup_group))

    def update(self, dt):
        super().update(dt)
        # Boss room: door opens only when boss is dead
        if not self.door.open and not self.boss.alive():
            self.door.unlock()

    def _check_door(self):
        # Only open on boss death (handled above), but still use door collision
        if self.door.open and self.door.rect.colliderect(self.player.rect):
            self._go_next()

    def draw(self, surface):
        super().draw(surface)
        # Override HUD to include boss bar
        if self.boss.alive():
            hud.draw(surface, self.LABEL, self.boss)
        else:
            hud.draw(surface, self.LABEL)
