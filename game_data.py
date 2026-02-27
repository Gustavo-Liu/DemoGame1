# Global game state — single source of truth (no mutations on base values)

selected_class: str  = ""
max_hp: int          = 100
current_hp: int      = 100
base_speed: float    = 120.0
weapon_type: str     = ""
base_damage: float   = 10.0

active_buffs: list   = []   # [{"type": str, "remaining": float}]
shield_active: bool  = False


def get_effective_speed() -> float:
    bonus = sum(0.3 for b in active_buffs if b["type"] == "speed_crystal")
    return base_speed * (1.0 + bonus)


def get_effective_damage() -> float:
    bonus = sum(0.5 for b in active_buffs if b["type"] == "power_rune")
    return base_damage * (1.0 + bonus)


def apply_buff(buff_type: str) -> None:
    global current_hp, shield_active, active_buffs
    from constants import BUFF_DURATION
    if buff_type == "health_potion":
        restore = int(max_hp * 0.3)
        current_hp = min(current_hp + restore, max_hp)
        return
    if buff_type == "shield_orb":
        shield_active = True
        return
    duration = BUFF_DURATION.get(buff_type, 0.0)
    # Refresh if already active
    for b in active_buffs:
        if b["type"] == buff_type:
            b["remaining"] = duration
            return
    active_buffs = active_buffs + [{"type": buff_type, "remaining": duration}]


def tick_buffs(dt: float) -> None:
    global active_buffs
    active_buffs = [
        {**b, "remaining": b["remaining"] - dt}
        for b in active_buffs
        if b["remaining"] - dt > 0
    ]


def take_damage(amount: float) -> bool:
    """Returns True if player died."""
    global current_hp, shield_active
    if shield_active:
        shield_active = False
        return False
    current_hp = max(0, current_hp - int(amount))
    return current_hp <= 0


def setup_from_class(name: str) -> None:
    global selected_class, max_hp, current_hp, base_speed
    global weapon_type, base_damage, active_buffs, shield_active
    from constants import CLASSES
    c = CLASSES[name]
    selected_class = name
    max_hp         = c["max_hp"]
    current_hp     = max_hp
    base_speed     = c["speed"]
    weapon_type    = c["weapon"]
    base_damage    = c["damage_mult"] * 10.0
    active_buffs   = []
    shield_active  = False


def reset() -> None:
    global selected_class, max_hp, current_hp, base_speed
    global weapon_type, base_damage, active_buffs, shield_active
    selected_class = ""
    max_hp         = 100
    current_hp     = 100
    base_speed     = 120.0
    weapon_type    = ""
    base_damage    = 10.0
    active_buffs   = []
    shield_active  = False
