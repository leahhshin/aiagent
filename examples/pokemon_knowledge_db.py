"""Pokemon VGC competitive knowledge base.

Stores move pools, abilities, stats, and competitive viability for making
smarter heuristic decisions without needing LLM calls.
"""

# VGC Competitive Pokemon Knowledge Base
POKEMON_KNOWLEDGE = {
    # === TIER 1: S-Tier Meta Pokemon ===
    "chi-yu": {
        "tier": "S",
        "role": "attacker",
        "best_moves": ["heat-wave", "protect", "flash-cannon", "calm-mind"],
        "key_moves": ["heat-wave"],  # Signature spread damage move
        "abilities": ["flash-fire"],
        "stats": {"speed": 55, "spa": 145, "spd": 65},  # Special attacker
        "coverage": ["fire", "steel"],
        "synergy_with": ["amoonguss", "grimmsnarl", "iron-valiant"],
        "strategy": "spread_damage",  # Hit both opponents with Heat Wave
        "win_conditions": ["chip_damage", "offensive_pressure"],
    },
    
    "amoonguss": {
        "tier": "S",
        "role": "support",
        "best_moves": ["spore", "rage-powder", "sludge-bomb", "protect"],
        "key_moves": ["spore", "rage-powder"],  # Control moves
        "abilities": ["regenerator"],
        "stats": {"speed": 30, "spd": 100},  # Slow support Pokemon
        "coverage": ["grass", "poison"],
        "synergy_with": ["chi-yu", "dragonite", "gyarados"],
        "strategy": "control",  # Redirect damage, disable opponents
        "win_conditions": ["status_control", "damage_redirect"],
    },
    
    "indeedee-f": {
        "tier": "S",
        "role": "support",
        "best_moves": ["tailwind", "follow-me", "protect", "psychic"],
        "key_moves": ["tailwind", "follow-me"],  # Speed support + redirect
        "abilities": ["follow-me"],  # Built-in redirect
        "stats": {"speed": 85, "spa": 85},
        "coverage": ["psychic"],
        "synergy_with": ["gyarados", "dragonite", "flutter-mane"],
        "strategy": "speed_control",  # Set Tailwind for fast sweepers
        "win_conditions": ["speed_advantage", "damage_redirect"],
    },
    
    "dragonite": {
        "tier": "S",
        "role": "attacker",
        "best_moves": ["extreme-speed", "outrage", "protect", "earthquake"],
        "key_moves": ["extreme-speed"],  # Priority move
        "abilities": ["multiscale"],
        "stats": {"speed": 80, "atk": 134, "spa": 100},  # Mixed attacker
        "coverage": ["dragon", "ground"],
        "synergy_with": ["amoonguss", "indeedee-f", "torkoal"],
        "strategy": "priority_sweep",
        "win_conditions": ["priority_damage", "knockout"],
    },
    
    "gyarados": {
        "tier": "S",
        "role": "attacker",
        "best_moves": ["waterfall", "power-whip", "protect", "bounce"],
        "key_moves": ["waterfall"],  # STAB priority move
        "abilities": ["intimidate"],  # Stat lowering ability
        "stats": {"speed": 81, "atk": 125},
        "coverage": ["water", "grass"],
        "synergy_with": ["indeedee-f", "torkoal", "amoonguss"],
        "strategy": "physical_sweep",
        "win_conditions": ["intimidate_setup", "physical_damage"],
    },
    
    "iron-valiant": {
        "tier": "S",
        "role": "attacker",
        "best_moves": ["moonblast", "close-combat", "protect", "shadow-ball"],
        "key_moves": ["moonblast", "close-combat"],
        "abilities": ["quark-drive"],  # Speed boost
        "stats": {"speed": 116, "atk": 120, "spa": 120},  # Very fast
        "coverage": ["fairy", "fighting", "ghost"],
        "synergy_with": ["chi-yu", "grimmsnarl", "flutter-mane"],
        "strategy": "fast_attacker",
        "win_conditions": ["speed_advantage", "coverage"],
    },
    
    "flutter-mane": {
        "tier": "S",
        "role": "attacker",
        "best_moves": ["shadow-ball", "protect", "dazzling-gleam", "calm-mind"],
        "key_moves": ["shadow-ball", "dazzling-gleam"],  # Spread damage move
        "abilities": ["protean"],  # Type-changing ability
        "stats": {"speed": 111, "spa": 136},
        "coverage": ["ghost", "fairy"],
        "synergy_with": ["iron-valiant", "chi-yu", "grimmsnarl"],
        "strategy": "special_attacker",
        "win_conditions": ["spread_damage", "coverage"],
    },
    
    "torkoal": {
        "tier": "A",
        "role": "support",
        "best_moves": ["trick-room", "protect", "stealth-rock", "earthquake"],
        "key_moves": ["trick-room"],  # Speed reversal
        "abilities": ["drought"],
        "stats": {"speed": 20, "spd": 120},  # Very slow
        "coverage": ["fire", "ground"],
        "synergy_with": ["urshifu", "dragonite", "grimmsnarl"],
        "strategy": "trick_room",
        "win_conditions": ["speed_reversal", "slow_sweepers"],
    },
    
    "grimmsnarl": {
        "tier": "A",
        "role": "support",
        "best_moves": ["spirit-break", "protect", "reflect", "light-screen"],
        "key_moves": ["spirit-break"],
        "abilities": ["prankster"],  # Priority status moves
        "stats": {"speed": 68, "atk": 120},
        "coverage": ["dark", "fighting"],
        "synergy_with": ["iron-valiant", "flutter-mane", "urshifu"],
        "strategy": "screen_support",
        "win_conditions": ["screens_setup", "offensive_support"],
    },
    
    "urshifu": {
        "tier": "A",
        "role": "attacker",
        "best_moves": ["wicked-blow", "close-combat", "protect", "sucker-punch"],
        "key_moves": ["wicked-blow"],
        "abilities": ["unseen-fist"],  # Pierces protection
        "stats": {"speed": 97, "atk": 130},
        "coverage": ["water", "fighting"],
        "synergy_with": ["torkoal", "grimmsnarl", "indeedee-f"],
        "strategy": "fighting_sweep",
        "win_conditions": ["priority_damage", "piercing_damage"],
    },
    
    "glimmora": {
        "tier": "A",
        "role": "attacker",
        "best_moves": ["power-gem", "earth-power", "protect", "rock-slide"],
        "key_moves": ["power-gem"],
        "abilities": ["toxic-spikes"],
        "stats": {"speed": 86, "spa": 130},
        "coverage": ["rock", "ground"],
        "synergy_with": ["iron-valiant", "flutter-mane", "chi-yu"],
        "strategy": "special_attacker",
        "win_conditions": ["spread_damage", "setup"],
    },
}

# Move effectiveness in Doubles
MOVE_STRATEGY_VALUE = {
    # === Spread damage (damages both opponents) ===
    "heat-wave": {"doubles_value": 10, "type": "spread", "targets": "all"},
    "discharge": {"doubles_value": 10, "type": "spread", "targets": "all"},
    "dazzling-gleam": {"doubles_value": 9, "type": "spread", "targets": "all"},
    "explosion": {"doubles_value": 10, "type": "spread", "targets": "all"},
    "rock-slide": {"doubles_value": 8, "type": "spread", "targets": "all"},
    
    # === Redirect/Control (protects ally or redirects damage) ===
    "follow-me": {"doubles_value": 10, "type": "redirect", "targets": "self"},
    "rage-powder": {"doubles_value": 10, "type": "redirect", "targets": "self"},
    "ally-switch": {"doubles_value": 9, "type": "redirect", "targets": "self"},
    
    # === Priority (goes first) ===
    "extreme-speed": {"doubles_value": 9, "type": "priority", "priority": 2},
    "quick-attack": {"doubles_value": 5, "type": "priority", "priority": 1},
    "sucker-punch": {"doubles_value": 7, "type": "priority", "priority": 1},
    "aqua-jet": {"doubles_value": 6, "type": "priority", "priority": 1},
    
    # === Setup moves ===
    "trick-room": {"doubles_value": 10, "type": "setup", "targets": "all"},
    "tailwind": {"doubles_value": 9, "type": "setup", "targets": "ally"},
    "light-screen": {"doubles_value": 8, "type": "setup", "targets": "ally"},
    "reflect": {"doubles_value": 8, "type": "setup", "targets": "ally"},
    
    # === Status control ===
    "spore": {"doubles_value": 10, "type": "status", "effect": "sleep"},
    "toxic-spikes": {"doubles_value": 7, "type": "status", "effect": "poison"},
    "trick": {"doubles_value": 6, "type": "control", "effect": "swap"},
    
    # === Protection ===
    "protect": {"doubles_value": 9, "type": "protect", "targets": "self"},
    "wide-guard": {"doubles_value": 8, "type": "protect", "targets": "ally"},
}

# Synergy boosters (Pokemon that work really well together)
SYNERGY_BOOSTERS = {
    ("chi-yu", "amoonguss"): {
        "reason": "Heat Wave + Spore = offensive control",
        "combo_value": 25,
        "strategy": "spread_damage_control",
    },
    ("chi-yu", "grimmsnarl"): {
        "reason": "Heat Wave spreads while Grimmsnarl sets screens",
        "combo_value": 20,
        "strategy": "spread_damage_setup",
    },
    ("indeedee-f", "dragonite"): {
        "reason": "Tailwind + Extreme Speed priority sweep",
        "combo_value": 23,
        "strategy": "speed_priority",
    },
    ("indeedee-f", "gyarados"): {
        "reason": "Tailwind + Waterfall fast attack",
        "combo_value": 22,
        "strategy": "speed_control",
    },
    ("torkoal", "urshifu"): {
        "reason": "Trick Room + Wicked Blow slow sweep",
        "combo_value": 23,
        "strategy": "trick_room_slow",
    },
    ("flutter-mane", "iron-valiant"): {
        "reason": "Dazzling Gleam + Moonblast dual spread",
        "combo_value": 21,
        "strategy": "dual_spread",
    },
}


def get_pokemon_tier(pokemon_name: str) -> str:
    """Get competitive tier (S, A, B, C) for a Pokemon."""
    poke_data = POKEMON_KNOWLEDGE.get(pokemon_name.lower(), {})
    return poke_data.get("tier", "C")


def get_pokemon_role(pokemon_name: str) -> str:
    """Get the Pokemon's primary role in Doubles."""
    poke_data = POKEMON_KNOWLEDGE.get(pokemon_name.lower(), {})
    return poke_data.get("role", "attacker")


def get_best_moves(pokemon_name: str) -> list[str]:
    """Get the Pokemon's best competitive moves."""
    poke_data = POKEMON_KNOWLEDGE.get(pokemon_name.lower(), {})
    return poke_data.get("best_moves", [])


def get_key_moves(pokemon_name: str) -> list[str]:
    """Get the Pokemon's signature/key moves (usually spread damage or control)."""
    poke_data = POKEMON_KNOWLEDGE.get(pokemon_name.lower(), {})
    return poke_data.get("key_moves", [])


def should_prioritize_move(move_name: str) -> int:
    """Get priority score for a move in Doubles (0-10)."""
    move_name = move_name.lower().replace("_", "-")
    
    move_data = MOVE_STRATEGY_VALUE.get(move_name, {})
    if move_data:
        return move_data.get("doubles_value", 5)
    
    # Default scoring for unknown moves
    if any(kw in move_name for kw in ["spread", "wave", "discharge", "gleam"]):
        return 8
    if any(kw in move_name for kw in ["priority", "quick", "speed"]):
        return 7
    if any(kw in move_name for kw in ["protect", "screen", "setup"]):
        return 6
    
    return 3  # Normal damaging move


def get_move_strategy_type(move_name: str) -> str:
    """Categorize a move by its strategic purpose."""
    move_name = move_name.lower().replace("_", "-")
    move_data = MOVE_STRATEGY_VALUE.get(move_name, {})
    return move_data.get("type", "attack")


def get_pokemon_synergy_partners(pokemon_name: str) -> list[str]:
    """Get list of Pokemon that synergize well with this one."""
    poke_data = POKEMON_KNOWLEDGE.get(pokemon_name.lower(), {})
    return poke_data.get("synergy_with", [])


def is_meta_pokemon(pokemon_name: str) -> bool:
    """Check if a Pokemon is meta-relevant (Tier A or S)."""
    tier = get_pokemon_tier(pokemon_name)
    return tier in ["S", "A"]


def get_win_condition_for_pokemon(pokemon_name: str) -> list[str]:
    """Get the typical win conditions for this Pokemon."""
    poke_data = POKEMON_KNOWLEDGE.get(pokemon_name.lower(), {})
    return poke_data.get("win_conditions", [])
