SCREEN_W = 640
SCREEN_H = 360
FPS      = 60
TITLE    = "Pixel Action Game"

# Play area (inside walls)
WALL_T      = 20
PLAY_LEFT   = WALL_T
PLAY_TOP    = WALL_T
PLAY_RIGHT  = SCREEN_W - WALL_T
PLAY_BOTTOM = SCREEN_H - WALL_T

# ── Colors ──────────────────────────────────────────────────────────────────
BLACK    = (0,   0,   0)
WHITE    = (255, 255, 255)
GRAY     = (100, 100, 100)

BG_MENU  = (13,  13,  31)
BG_R1    = (26,  20,  13)
BG_R2    = (20,  13,  26)
BG_BOSS  = (13,   5,  20)

WALL_R1  = (64,  51,  38)
WALL_R2  = (56,  41,  66)
WALL_BOSS= (46,  20,  56)

FLOOR_R1 = (38,  31,  20)
FLOOR_R2 = (31,  26,  36)
FLOOR_BOSS=(23,  13,  31)

COL_PLAYER  = (51,  153, 255)
COL_WARRIOR = (204, 77,  77)
COL_RANGER  = (77,  204, 77)
COL_MAGE    = (102, 102, 255)

COL_NORMAL  = (217, 51,  51)
COL_ELITE   = (179, 26,  179)
COL_BOSS    = (51,  13,  102)

COL_HP     = (255, 51,  51)
COL_SPEED  = (230, 230, 26)
COL_POWER  = (255, 128, 0)
COL_SHIELD = (51,  204, 255)

COL_SWORD  = (230, 217, 51)
COL_BOW    = (128, 77,  26)
COL_STAFF  = (128, 51,  230)
COL_ARROW  = (230, 191, 26)
COL_PROJ   = (128, 51,  255)
COL_EBULLET= (255, 102, 0)

# ── Class definitions ────────────────────────────────────────────────────────
CLASSES = {
    "Warrior": {
        "max_hp": 150, "speed": 100.0, "weapon": "sword",
        "damage_mult": 1.2, "color": COL_WARRIOR,
        "desc": "Tanky melee. High HP, powerful sword strikes.",
    },
    "Ranger": {
        "max_hp": 100, "speed": 140.0, "weapon": "bow",
        "damage_mult": 1.0, "color": COL_RANGER,
        "desc": "Agile ranged. Keep distance, kite enemies.",
    },
    "Mage": {
        "max_hp": 70, "speed": 110.0, "weapon": "staff",
        "damage_mult": 1.8, "color": COL_MAGE,
        "desc": "Fragile but devastating. AoE blasts.",
    },
}

# ── Buff durations ───────────────────────────────────────────────────────────
BUFF_DURATION = {
    "health_potion": 0.0,
    "speed_crystal": 10.0,
    "power_rune":     8.0,
    "shield_orb":     0.0,
}
