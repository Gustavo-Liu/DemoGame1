import math
import random
import pygame
import game_data
from constants import COL_BOSS, COL_EBULLET, WHITE


class EnemyBullet(pygame.sprite.Sprite):
    SPEED    = 110.0
    LIFETIME = 3.5

    def __init__(self, pos, direction, damage, groups):
        super().__init__(groups)
        self.image  = pygame.Surface((12, 12), pygame.SRCALPHA)
        pygame.draw.circle(self.image, COL_EBULLET, (6, 6), 6)
        self.rect   = self.image.get_rect(center=pos)
        self.pos    = pygame.math.Vector2(pos)
        self.vel    = direction * self.SPEED
        self.damage = damage
        self._life  = self.LIFETIME

    def update(self, dt):
        self.pos += self.vel * dt
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        self._life -= dt
        if self._life <= 0:
            self.kill()


class Boss(pygame.sprite.Sprite):
    SIZE         = (36, 44)
    MAX_HP       = 300
    SPEED_P1     = 55.0
    SPEED_P2     = 90.0

    PHASE_ONE    = 0
    PHASE_TRANS  = 1
    PHASE_TWO    = 2

    def __init__(self, pos, groups, bullet_group, pickup_group):
        super().__init__(groups)
        self.image   = pygame.Surface(self.SIZE)
        self.image.fill(COL_BOSS)
        # Draw eye
        pygame.draw.rect(self.image, (255, 77, 0), (10, 12, 16, 8))
        self.rect    = self.image.get_rect(center=pos)
        self.pos     = pygame.math.Vector2(pos)

        self.hp      = self.MAX_HP
        self.max_hp  = self.MAX_HP
        self._phase  = self.PHASE_ONE

        self._melee_cd   = 0.0
        self._proj_cd    = 0.0
        self._stun_timer = 0.0
        self._trans_done = False

        self.bullet_group = bullet_group
        self.pickup_group = pickup_group
        self._enemy_group_ref = None   # set by boss room

    def update(self, dt, player):
        self._melee_cd = max(0.0, self._melee_cd - dt)
        self._proj_cd  = max(0.0, self._proj_cd  - dt)

        if self._stun_timer > 0:
            self._stun_timer -= dt
            if self._stun_timer <= 0 and self._phase == self.PHASE_TRANS:
                self._phase = self.PHASE_TWO
            return

        if self._phase == self.PHASE_ONE:
            self._do_phase(dt, player, self.SPEED_P1, 3, 2.5, 1.5)
        elif self._phase == self.PHASE_TWO:
            self._do_phase(dt, player, self.SPEED_P2, 5, 1.8, 1.0)

    def _do_phase(self, dt, player, speed, spray, proj_cd, melee_cd):
        dist = self.pos.distance_to(player.pos)
        if dist > 0:
            self.pos += (player.pos - self.pos).normalize() * speed * dt
            self.rect.center = (int(self.pos.x), int(self.pos.y))

        if self._melee_cd <= 0 and dist <= 36:
            player.take_damage(20.0)
            self._melee_cd = melee_cd

        if self._proj_cd <= 0:
            self._fire_spread(spray, player)
            self._proj_cd = proj_cd

    def _fire_spread(self, count, player):
        base = (player.pos - self.pos)
        base = base.normalize() if base.length() > 0 else pygame.math.Vector2(1, 0)
        step = math.tau / count
        for i in range(count):
            d = base.rotate_rad(step * i)
            spawn = self.pos + d * 22
            EnemyBullet((spawn.x, spawn.y), d, 15.0, self.bullet_group)

    def take_damage(self, amount):
        if self._phase == self.PHASE_TRANS:
            return
        self.hp = max(0, self.hp - int(amount))
        if self._phase == self.PHASE_ONE and self.hp <= self.MAX_HP // 2:
            self._trigger_transition()
        elif self.hp <= 0:
            self.kill()

    def _trigger_transition(self):
        self._phase      = self.PHASE_TRANS
        self._stun_timer = 2.0

        # Drop health item
        from entities.pickup import PickupItem
        PickupItem((self.pos.x, self.pos.y - 30), "health_potion", self.pickup_group)

        # Summon 2 normal enemies
        if self._enemy_group_ref is not None:
            from entities.enemies import NormalEnemy
            for _ in range(2):
                ox = random.uniform(-60, 60)
                oy = random.uniform(-60, 60)
                NormalEnemy(
                    (self.pos.x + ox, self.pos.y + oy),
                    self._enemy_group_ref,
                    self.pickup_group,
                )

    def draw_hpbar(self, surface):
        """Small bar above the boss sprite (called by base_room draw loop)."""
        bar_w = self.SIZE[0] + 8
        bar_h = 5
        x = self.rect.centerx - bar_w // 2
        y = self.rect.top - 10
        pygame.draw.rect(surface, (60, 0, 60),    (x, y, bar_w, bar_h))
        filled = int(bar_w * self.hp / self.max_hp)
        if filled > 0:
            pygame.draw.rect(surface, (160, 20, 200), (x, y, filled, bar_h))

    def draw_hud_bar(self, surface, x, y, w, h):
        """Wide bar drawn in HUD at the bottom of the screen."""
        pygame.draw.rect(surface, (60, 0, 60), (x, y, w, h))
        filled = int(w * self.hp / self.max_hp)
        if filled > 0:
            pygame.draw.rect(surface, (160, 20, 200), (x, y, filled, h))
