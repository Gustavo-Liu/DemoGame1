import pygame
import game_data
from constants import PLAY_LEFT, PLAY_TOP, PLAY_RIGHT, PLAY_BOTTOM, COL_PLAYER


class Player(pygame.sprite.Sprite):
    DASH_SPEED    = 320.0
    DASH_DURATION = 0.18
    DASH_COOLDOWN = 1.5
    SIZE          = (16, 24)

    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = pygame.Surface(self.SIZE)
        self.image.fill(COL_PLAYER)
        self.rect    = self.image.get_rect(center=pos)
        self.pos     = pygame.math.Vector2(pos)
        self.vel     = pygame.math.Vector2(0, 0)

        # Dash state
        self._dash_timer = 0.0
        self._dash_cd    = 0.0
        self._dashing    = False
        self._dash_dir   = pygame.math.Vector2(1, 0)
        self.iframe      = False

        # Weapon (set by room after creation)
        self.weapon      = None
        # Groups injected by room so weapons can spawn projectiles
        self.proj_group  = None
        self.enemy_group = None

        self._build_weapon()

    def _build_weapon(self):
        from entities.weapons import Sword, Bow, Staff
        wt = game_data.weapon_type
        if wt == "sword":
            self.weapon = Sword()
        elif wt == "bow":
            self.weapon = Bow()
        else:
            self.weapon = Staff()

    # ── Input ──────────────────────────────────────────────────────────────
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._do_attack()
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_z,):
                self._do_attack()
            if event.key == pygame.K_SPACE:
                self._try_dash()

    def _do_attack(self):
        if self.weapon and self.proj_group is not None:
            origin = pygame.math.Vector2(self.rect.center)
            self.weapon.try_attack(origin, self.proj_group, self.enemy_group)

    def _try_dash(self):
        if self._dash_cd > 0 or self._dashing:
            return
        keys = pygame.key.get_pressed()
        dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN])  - int(keys[pygame.K_w] or keys[pygame.K_UP])
        v  = pygame.math.Vector2(dx, dy)
        self._dash_dir = v.normalize() if v.length() > 0 else pygame.math.Vector2(1, 0)
        self._dashing    = True
        self.iframe      = True
        self._dash_timer = self.DASH_DURATION
        self._dash_cd    = self.DASH_COOLDOWN

    # ── Update ─────────────────────────────────────────────────────────────
    def update(self, dt, walls):
        game_data.tick_buffs(dt)

        if self._dash_cd > 0:
            self._dash_cd -= dt

        if self._dashing:
            self._dash_timer -= dt
            self.vel = self._dash_dir * self.DASH_SPEED
            if self._dash_timer <= 0:
                self._dashing = False
                self.iframe   = False
        else:
            keys = pygame.key.get_pressed()
            dx = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
            dy = int(keys[pygame.K_s] or keys[pygame.K_DOWN])  - int(keys[pygame.K_w] or keys[pygame.K_UP])
            v  = pygame.math.Vector2(dx, dy)
            spd = game_data.get_effective_speed()
            self.vel = v.normalize() * spd if v.length() > 0 else pygame.math.Vector2(0, 0)

        self.pos.x += self.vel.x * dt
        self.rect.centerx = int(self.pos.x)
        self._collide_x(walls)

        self.pos.y += self.vel.y * dt
        self.rect.centery = int(self.pos.y)
        self._collide_y(walls)

        # Clamp to play area
        self.rect.clamp_ip(pygame.Rect(PLAY_LEFT, PLAY_TOP,
                                       PLAY_RIGHT - PLAY_LEFT, PLAY_BOTTOM - PLAY_TOP))
        self.pos.update(self.rect.center)

        # Aim weapon toward mouse
        if self.weapon:
            mx, my = pygame.mouse.get_pos()
            origin = pygame.math.Vector2(self.rect.center)
            target = pygame.math.Vector2(mx, my)
            self.weapon.face_toward(origin, target)
            self.weapon.update(dt, target)

    def _collide_x(self, walls):
        for wall in walls:
            if self.rect.colliderect(wall.rect):
                if self.vel.x > 0:
                    self.rect.right = wall.rect.left
                elif self.vel.x < 0:
                    self.rect.left  = wall.rect.right
                self.pos.x = self.rect.centerx

    def _collide_y(self, walls):
        for wall in walls:
            if self.rect.colliderect(wall.rect):
                if self.vel.y > 0:
                    self.rect.bottom = wall.rect.top
                elif self.vel.y < 0:
                    self.rect.top    = wall.rect.bottom
                self.pos.y = self.rect.centery

    def take_damage(self, amount):
        if self.iframe:
            return
        game_data.take_damage(amount)

    # ── Draw ───────────────────────────────────────────────────────────────
    def draw_weapon(self, surface):
        if self.weapon:
            self.weapon.draw(surface, self.rect.center)
