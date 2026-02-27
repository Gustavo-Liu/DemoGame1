import math
import pygame
import game_data
from constants import (
    COL_SWORD, COL_ARROW, COL_PROJ, COL_STAFF, COL_BOW,
    PLAY_LEFT, PLAY_TOP, PLAY_RIGHT, PLAY_BOTTOM,
)


# ── Projectile sprites ────────────────────────────────────────────────────────

class Arrow(pygame.sprite.Sprite):
    SPEED    = 280.0
    LIFETIME = 2.5

    def __init__(self, pos, direction, damage, groups):
        super().__init__(groups)
        self.image    = pygame.Surface((10, 4))
        self.image.fill(COL_ARROW)
        self.rect     = self.image.get_rect(center=pos)
        self.pos      = pygame.math.Vector2(pos)
        self.vel      = direction * self.SPEED
        self.damage   = damage
        self._life    = self.LIFETIME

    def update(self, dt):
        self.pos  += self.vel * dt
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        self._life -= dt
        if self._life <= 0 or not _in_room(self.rect):
            self.kill()


class StaffBall(pygame.sprite.Sprite):
    SPEED    = 160.0
    LIFETIME = 3.0
    AOE      = 35

    def __init__(self, pos, direction, damage, groups):
        super().__init__(groups)
        self.image  = pygame.Surface((14, 14), pygame.SRCALPHA)
        pygame.draw.circle(self.image, COL_PROJ, (7, 7), 7)
        self.rect   = self.image.get_rect(center=pos)
        self.pos    = pygame.math.Vector2(pos)
        self.vel    = direction * self.SPEED
        self.damage = damage
        self._life  = self.LIFETIME

    def update(self, dt):
        self.pos  += self.vel * dt
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        self._life -= dt
        if self._life <= 0 or not _in_room(self.rect):
            self.kill()

    def explode(self, enemy_group):
        for enemy in list(enemy_group):
            dist = pygame.math.Vector2(self.rect.center).distance_to(enemy.rect.center)
            if dist <= self.AOE:
                enemy.take_damage(self.damage)
        self.kill()


# ── Weapons (owned by player, not sprites) ────────────────────────────────────

class Sword:
    COOLDOWN  = 0.5
    DURATION  = 0.2
    REACH     = 32

    def __init__(self):
        self._cd      = 0.0
        self._active  = 0.0
        self.angle    = 0.0   # radians, toward mouse

    def update(self, dt, _mouse_pos):
        if self._cd > 0:
            self._cd -= dt
        if self._active > 0:
            self._active -= dt

    def face_toward(self, origin, target):
        dx = target.x - origin.x
        dy = target.y - origin.y
        self.angle = math.atan2(dy, dx)

    def try_attack(self, origin, proj_group, enemy_group):
        if self._cd > 0:
            return
        self._cd     = self.COOLDOWN
        self._active = self.DURATION
        # Instant arc hit
        damage = game_data.get_effective_damage()
        cx = origin.x + math.cos(self.angle) * self.REACH
        cy = origin.y + math.sin(self.angle) * self.REACH
        hit_rect = pygame.Rect(cx - 18, cy - 9, 36, 18)
        for enemy in list(enemy_group):
            if hit_rect.colliderect(enemy.rect):
                enemy.take_damage(damage)

    def draw(self, surface, origin):
        if self._active > 0:
            cx = origin[0] + math.cos(self.angle) * 20
            cy = origin[1] + math.sin(self.angle) * 20
            blade = pygame.Rect(cx - 16, cy - 4, 32, 8)
            pygame.draw.rect(surface, COL_SWORD, blade, border_radius=2)


class Bow:
    COOLDOWN = 0.5

    def __init__(self):
        self._cd   = 0.0
        self.angle = 0.0

    def update(self, dt, _mouse_pos):
        if self._cd > 0:
            self._cd -= dt

    def face_toward(self, origin, target):
        dx = target.x - origin.x
        dy = target.y - origin.y
        self.angle = math.atan2(dy, dx)

    def try_attack(self, origin, proj_group, enemy_group):
        if self._cd > 0:
            return
        self._cd = self.COOLDOWN
        direction = pygame.math.Vector2(math.cos(self.angle), math.sin(self.angle))
        spawn = (origin.x + direction.x * 14, origin.y + direction.y * 14)
        Arrow(spawn, direction, game_data.get_effective_damage(), proj_group)

    def draw(self, surface, origin):
        ex = origin[0] + math.cos(self.angle) * 14
        ey = origin[1] + math.sin(self.angle) * 14
        pygame.draw.line(surface, COL_BOW, origin, (int(ex), int(ey)), 3)


class Staff:
    COOLDOWN = 1.2

    def __init__(self):
        self._cd   = 0.0
        self.angle = 0.0

    def update(self, dt, _mouse_pos):
        if self._cd > 0:
            self._cd -= dt

    def face_toward(self, origin, target):
        dx = target.x - origin.x
        dy = target.y - origin.y
        self.angle = math.atan2(dy, dx)

    def try_attack(self, origin, proj_group, enemy_group):
        if self._cd > 0:
            return
        self._cd  = self.COOLDOWN
        direction = pygame.math.Vector2(math.cos(self.angle), math.sin(self.angle))
        spawn = (origin.x + direction.x * 16, origin.y + direction.y * 16)
        damage = game_data.get_effective_damage() * 1.5
        StaffBall(spawn, direction, damage, proj_group)

    def draw(self, surface, origin):
        ex = origin[0] + math.cos(self.angle) * 18
        ey = origin[1] + math.sin(self.angle) * 18
        pygame.draw.line(surface, COL_STAFF, origin, (int(ex), int(ey)), 4)
        pygame.draw.circle(surface, COL_PROJ, (int(ex), int(ey)), 4)


def _in_room(rect):
    return (rect.right > PLAY_LEFT and rect.left < PLAY_RIGHT
            and rect.bottom > PLAY_TOP and rect.top < PLAY_BOTTOM)
