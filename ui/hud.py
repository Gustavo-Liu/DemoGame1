import pygame
import game_data
from constants import (
    SCREEN_W, SCREEN_H, WHITE, BLACK, GRAY,
    COL_HP, COL_SPEED, COL_POWER, COL_SHIELD,
)

_BUFF_COLORS = {
    "speed_crystal": COL_SPEED,
    "power_rune":    COL_POWER,
    "shield_orb":    COL_SHIELD,
    "health_potion": COL_HP,
}

_font_small  = None
_font_medium = None


def _fonts():
    global _font_small, _font_medium
    if _font_small is None:
        _font_small  = pygame.font.Font(None, 18)
        _font_medium = pygame.font.Font(None, 22)
    return _font_small, _font_medium


def draw(surface, room_label: str, boss=None):
    small, medium = _fonts()

    # ── HP bar ────────────────────────────────────────────────────────────
    hp_ratio = game_data.current_hp / max(game_data.max_hp, 1)
    bar_x, bar_y, bar_w, bar_h = 8, 8, 120, 12
    pygame.draw.rect(surface, (80, 0, 0),    (bar_x, bar_y, bar_w, bar_h))
    pygame.draw.rect(surface, (220, 40, 40), (bar_x, bar_y, int(bar_w * hp_ratio), bar_h))
    pygame.draw.rect(surface, GRAY,          (bar_x, bar_y, bar_w, bar_h), 1)
    hp_text = small.render(f"HP {game_data.current_hp}/{game_data.max_hp}", True, WHITE)
    surface.blit(hp_text, (bar_x + bar_w + 6, bar_y))

    # ── Shield icon ───────────────────────────────────────────────────────
    if game_data.shield_active:
        _draw_buff_tag(surface, small, "SHIELD", COL_SHIELD, bar_x, bar_y + 16)

    # ── Buff timers ───────────────────────────────────────────────────────
    bx = bar_x
    by = bar_y + (32 if game_data.shield_active else 16)
    for buff in game_data.active_buffs:
        color = _BUFF_COLORS.get(buff["type"], WHITE)
        label = f"{buff['type'].split('_')[0].upper()} {buff['remaining']:.0f}s"
        _draw_buff_tag(surface, small, label, color, bx, by)
        by += 14

    # ── Room label (top center) ───────────────────────────────────────────
    txt = small.render(room_label, True, WHITE)
    surface.blit(txt, (SCREEN_W // 2 - txt.get_width() // 2, 8))

    # ── Boss HP bar (bottom) ──────────────────────────────────────────────
    if boss is not None and boss.alive():
        bbar_w = SCREEN_W - 40
        bbar_h = 14
        bbar_x = 20
        bbar_y = SCREEN_H - bbar_h - 8
        boss.draw_hud_bar(surface, bbar_x, bbar_y, bbar_w, bbar_h)
        lbl = small.render("BOSS", True, WHITE)
        surface.blit(lbl, (bbar_x, bbar_y - 14))


def _draw_buff_tag(surface, font, text, color, x, y):
    txt = font.render(f"[{text}]", True, color)
    surface.blit(txt, (x, y))
