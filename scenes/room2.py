from constants import BG_R2, WALL_R2, FLOOR_R2
from scenes.base_room import BaseRoom
from entities.enemies import NormalEnemy, EliteEnemy
from entities.pickup  import PickupItem


class Room2(BaseRoom):
    LABEL       = "Room 2  -  Elites spotted!"
    BG_COLOR    = BG_R2
    WALL_COLOR  = WALL_R2
    FLOOR_COLOR = FLOOR_R2

    @property
    def NEXT_SCENE(self):
        from scenes.boss_room import BossRoom
        return BossRoom

    def _populate(self):
        NormalEnemy((300, 130), (self.all_sprites, self.enemy_group), self.pickup_group)
        NormalEnemy((350, 260), (self.all_sprites, self.enemy_group), self.pickup_group)
        EliteEnemy( (450, 160), (self.all_sprites, self.enemy_group), self.pickup_group)
        EliteEnemy( (480, 280), (self.all_sprites, self.enemy_group), self.pickup_group)

        PickupItem((160, 110), "power_rune",  (self.all_sprites, self.pickup_group))
        PickupItem((160, 260), "shield_orb",  (self.all_sprites, self.pickup_group))
