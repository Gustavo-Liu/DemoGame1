import pygame
import game_data
from constants import COL_HP, COL_SPEED, COL_POWER, COL_SHIELD

_COLORS = {
    "health_potion": COL_HP,
    "speed_crystal": COL_SPEED,
    "power_rune":    COL_POWER,
    "shield_orb":    COL_SHIELD,
}


class PickupItem(pygame.sprite.Sprite):
    SIZE = (14, 14)

    def __init__(self, pos, buff_type, groups):
        super().__init__(groups)
        self.buff_type = buff_type
        color          = _COLORS.get(buff_type, (255, 255, 255))
        self.image     = pygame.Surface(self.SIZE, pygame.SRCALPHA)
        pygame.draw.rect(self.image, color, (0, 0, *self.SIZE), border_radius=3)
        self.rect      = self.image.get_rect(center=pos)

    def collect(self):
        game_data.apply_buff(self.buff_type)
        self.kill()
