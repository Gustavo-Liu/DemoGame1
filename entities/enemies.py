import random
import pygame
import game_data
from constants import COL_NORMAL, COL_ELITE, WHITE


class BaseEnemy(pygame.sprite.Sprite):
    SIZE         = (18, 24)
    COLOR        = COL_NORMAL
    MAX_HP       = 40
    SPEED        = 65.0
    DETECT_R     = 110.0
    ATTACK_R     = 22.0
    ATTACK_DMG   = 8.0
    ATTACK_CD    = 1.2
    DROP_CHANCE  = 0.25

    # States
    PATROL = 0
    CHASE  = 1
    ATTACK = 2
    DEAD   = 3

    def __init__(self, pos, groups, pickup_group=None):
        super().__init__(groups)
        self.image      = pygame.Surface(self.SIZE)
        self.image.fill(self.COLOR)
        self.rect       = self.image.get_rect(center=pos)
        self.pos        = pygame.math.Vector2(pos)

        self.hp         = self.MAX_HP
        self.max_hp     = self.MAX_HP
        self._state     = self.PATROL
        self._attack_cd = 0.0
        self._patrol_origin = pygame.math.Vector2(pos)
        self._patrol_dir    = 1.0

        self.pickup_group = pickup_group
        self._player_ref  = None

    # ── State machine ───────────────────────────────────────────────────────
    def update(self, dt, player):
        if self._state == self.DEAD:
            return
        self._player_ref = player
        self._attack_cd  = max(0.0, self._attack_cd - dt)

        dist = self.pos.distance_to(player.pos)

        if self._state == self.PATROL:
            self._do_patrol(dt)
            if dist <= self.DETECT_R:
                self._state = self.CHASE

        elif self._state == self.CHASE:
            self._do_chase(dt, player, dist)

        elif self._state == self.ATTACK:
            self._do_attack_state(player, dist)

    def _do_patrol(self, dt):
        self.pos.x += self._patrol_dir * self.SPEED * 0.5 * dt
        if abs(self.pos.x - self._patrol_origin.x) >= 60:
            self._patrol_dir *= -1
        self._sync_rect()

    def _do_chase(self, dt, player, dist):
        if dist <= self.ATTACK_R:
            self._state = self.ATTACK
            return
        if dist > self.DETECT_R * 1.5:
            self._state = self.PATROL
            return
        direction = (player.pos - self.pos).normalize()
        self.pos  += direction * self.SPEED * dt
        self._sync_rect()

    def _do_attack_state(self, player, dist):
        if dist > self.ATTACK_R * 1.2:
            self._state = self.CHASE
            return
        if self._attack_cd <= 0.0:
            player.take_damage(self.ATTACK_DMG)
            self._attack_cd = self.ATTACK_CD

    def _sync_rect(self):
        self.rect.center = (int(self.pos.x), int(self.pos.y))

    # ── Damage ──────────────────────────────────────────────────────────────
    def take_damage(self, amount):
        if self._state == self.DEAD:
            return
        self.hp = max(0, self.hp - int(amount))
        if self.hp <= 0:
            self._die()
        elif self._state == self.PATROL:
            self._state = self.CHASE

    def _die(self):
        self._state = self.DEAD
        self._maybe_drop()
        self.kill()

    def _maybe_drop(self):
        if self.pickup_group is None or random.random() > self.DROP_CHANCE:
            return
        from entities.pickup import PickupItem
        buff = random.choice(["health_potion", "speed_crystal", "power_rune", "shield_orb"])
        PickupItem(self.rect.center, buff, self.pickup_group)

    # ── Draw HP bar ─────────────────────────────────────────────────────────
    def draw_hpbar(self, surface):
        bar_w = self.SIZE[0] + 4
        bar_h = 4
        x = self.rect.centerx - bar_w // 2
        y = self.rect.top - 8
        pygame.draw.rect(surface, (80, 0, 0), (x, y, bar_w, bar_h))
        filled = int(bar_w * self.hp / self.max_hp)
        if filled > 0:
            pygame.draw.rect(surface, (200, 40, 40), (x, y, filled, bar_h))


class NormalEnemy(BaseEnemy):
    pass


class EliteEnemy(BaseEnemy):
    SIZE       = (20, 28)
    COLOR      = COL_ELITE
    MAX_HP     = 90
    SPEED      = 75.0
    ATTACK_DMG = 14.0
    ATTACK_R   = 24.0
    DROP_CHANCE= 0.5

    DASH_SPEED = 250.0
    DASH_DUR   = 0.35
    DASH_CD    = 4.0

    def __init__(self, pos, groups, pickup_group=None):
        super().__init__(pos, groups, pickup_group)
        self._dash_active = False
        self._dash_dir    = pygame.math.Vector2(1, 0)
        self._dash_timer  = 0.0
        self._dash_cd     = 0.0

    def update(self, dt, player):
        if self._state == self.DEAD:
            return
        self._dash_cd = max(0.0, self._dash_cd - dt)

        if self._dash_active:
            self._dash_timer -= dt
            self.pos += self._dash_dir * self.DASH_SPEED * dt
            self._sync_rect()
            if self._dash_timer <= 0:
                self._dash_active = False
            return

        super().update(dt, player)

        # Trigger dash when chasing
        if self._state == self.CHASE and self._dash_cd <= 0:
            self._start_dash(player)

    def _start_dash(self, player):
        direction = (player.pos - self.pos)
        if direction.length() == 0:
            return
        self._dash_dir    = direction.normalize()
        self._dash_active = True
        self._dash_timer  = self.DASH_DUR
        self._dash_cd     = self.DASH_CD
