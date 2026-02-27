from constants import BG_R1, WALL_R1, FLOOR_R1, SCREEN_W, SCREEN_H
from scenes.base_room import BaseRoom
from entities.enemies import NormalEnemy
from entities.pickup  import PickupItem


class Room1(BaseRoom):
    LABEL       = "Room 1  -  Defeat all enemies!"
    BG_COLOR    = BG_R1
    WALL_COLOR  = WALL_R1
    FLOOR_COLOR = FLOOR_R1

    @property
    def NEXT_SCENE(self):
        from scenes.room2 import Room2
        return Room2

    def _populate(self):
        positions = [(300, 120), (420, 200), (350, 260),
                     (500, 150), (480, 290), (280, 200)]
        for pos in positions:
            NormalEnemy(pos, (self.all_sprites, self.enemy_group), self.pickup_group)

        PickupItem((160, 110), "health_potion", (self.all_sprites, self.pickup_group))
        PickupItem((160, 260), "speed_crystal", (self.all_sprites, self.pickup_group))
