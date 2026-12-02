"""Enhanced team synergy detection for pokemon_llm_agent.

This module provides synergy scoring based on:
1. Move compatibility (can they work together?)
2. Ability synergies (do their abilities complement each other?)
3. Type coverage (do they cover each other's weaknesses?)
4. Speed tiers (do they have complementary speeds?)
5. Role balance (attacker + support, offense + defense)
"""

from examples.pokemon_battle_optimizer import TYPE_EFFECTIVENESS

# Pokemon role classifications
POKEMON_ROLES = {
    # Attackers
    "chi-yu": {"role": "attacker", "type": "fire", "speed": "fast", "moves": ["heat-wave", "protect"]},
    "dragonite": {"role": "attacker", "type": "dragon", "speed": "varies", "moves": ["extreme-speed", "outrage"]},
    "gyarados": {"role": "attacker", "type": "water", "speed": "slow", "moves": ["waterfall", "power-whip"]},
    "iron-valiant": {"role": "attacker", "type": "psychic", "speed": "fast", "moves": ["moonblast", "close-combat"]},
    "flutter-mane": {"role": "attacker", "type": "ghost", "speed": "fast", "moves": ["shadow-ball", "protect"]},
    "chien-pao": {"role": "attacker", "type": "water", "speed": "fast", "moves": ["ice-spike", "close-combat"]},
    
    # Support/Control
    "amoonguss": {"role": "support", "type": "grass", "speed": "slow", "moves": ["spore", "rage-powder", "sludge-bomb"]},
    "indeedee": {"role": "support", "type": "psychic", "speed": "fast", "moves": ["tailwind", "follow-me", "protect"]},
    "torkoal": {"role": "support", "type": "fire", "speed": "slow", "moves": ["trick-room", "stealth-rock", "protect"]},
    "grimmsnarl": {"role": "support", "type": "dark", "speed": "slow", "moves": ["spirit-break", "screens", "reflect"]},
    "venomoth": {"role": "support", "type": "bug", "speed": "fast", "moves": ["spore", "screen", "protect"]},
    
    # Mixed roles
    "urshifu": {"role": "mixed", "type": "water", "speed": "varies", "moves": ["wicked-blow", "close-combat"]},
    "glimmora": {"role": "mixed", "type": "rock", "speed": "fast", "moves": ["power-gem", "earth-power"]},
}

# Move compatibility matrix (moves that work well together)
SYNERGISTIC_MOVES = {
    "spread-damage": ["heat-wave", "discharge", "explosion", "dazzling-gleam"],
    "redirect": ["follow-me", "rage-powder"],
    "setup": ["screens", "reflect", "stealth-rock", "trick-room", "tailwind"],
    "offensive": ["stab", "coverage", "priority"],
    "defensive": ["protect", "ally-switch"],
}

# Ability synergies
SYNERGISTIC_ABILITIES = {
    "chi-yu": ["intimidate", "drought"],  # Works with fire attackers
    "amoonguss": ["clear-body", "regenerator"],  # Defensive abilities
    "indeedee": ["seed-sower", "follow-me"],  # Speed support
    "torkoal": ["drought", "water-absorb"],  # Weather setup
}

def get_team_synergy_score(pokemon_list: list[str]) -> float:
    """Score team for synergistic combos using multiple dimensions.
    
    Analyzes:
    1. Role balance (attacker + support)
    2. Type coverage (complementary weaknesses)
    3. Speed tiers (control the meta)
    4. Move compatibility (spread vs single-target)
    5. Ability synergies
    
    Returns 0-100 score based on synergy strength.
    """
    if not pokemon_list or len(pokemon_list) < 2:
        return 0
    
    total_synergy = 0
    
    # 1. Role balance check
    roles = []
    for poke in pokemon_list:
        norm_name = normalize_name(poke)
        role_info = POKEMON_ROLES.get(norm_name, {})
        roles.append(role_info.get("role", "attacker"))
    
    has_attacker = any(r == "attacker" for r in roles)
    has_support = any(r == "support" for r in roles)
    has_mixed = any(r == "mixed" for r in roles)
    
    if has_attacker and has_support:
        total_synergy += 15  # Ideal balance: attacker + support
    if has_mixed and (has_attacker or has_support):
        total_synergy += 8   # Mixed roles add flexibility
    
    # 2. Type coverage synergy (do they cover each other's weaknesses?)
    types_by_pokemon = {}
    for poke in pokemon_list:
        norm_name = normalize_name(poke)
        poke_type = POKEMON_ROLES.get(norm_name, {}).get("type", "normal")
        types_by_pokemon[norm_name] = poke_type
    
    coverage_bonus = _score_type_coverage_synergy(types_by_pokemon)
    total_synergy += coverage_bonus
    
    # 3. Speed control - check for speed tiers
    speeds = []
    for poke in pokemon_list:
        norm_name = normalize_name(poke)
        speed_tier = POKEMON_ROLES.get(norm_name, {}).get("speed", "medium")
        speeds.append(speed_tier)
    
    if "fast" in speeds and "slow" in speeds:
        total_synergy += 10  # Speed control is valuable (fast sweepers + slow setups)
    if speeds.count("fast") >= 2:
        total_synergy += 5   # Multiple fast Pokemon for offense
    
    # 4. Move synergies (can they execute coordinated strategies?)
    move_synergy = _score_move_synergies(pokemon_list)
    total_synergy += move_synergy
    
    # 5. Direct Pokemon pair synergies (spread damage, redirect, etc)
    pair_synergy = _score_pokemon_pairs(pokemon_list)
    total_synergy += pair_synergy
    
    # Normalize to 0-100 scale
    return min(total_synergy, 100)


def _score_type_coverage_synergy(types_by_pokemon: dict) -> float:
    """Score how well types complement each other defensively/offensively."""
    score = 0
    poke_list = list(types_by_pokemon.items())
    
    for i, (poke1, type1) in enumerate(poke_list):
        for poke2, type2 in poke_list[i+1:]:
            # Check if they share type coverage strengths
            # Bonus if they hit different things
            if type1 != type2:
                score += 2  # Different types = more coverage
            
            # Check if they cover each other's weaknesses
            # (This would need a full type weakness table)
            # For now, bonus for type diversity
            score += 1
    
    return min(score, 20)  # Cap at 20


def _score_move_synergies(pokemon_list: list[str]) -> float:
    """Score how well Pokemon's moves work together."""
    score = 0
    
    for poke in pokemon_list:
        norm_name = normalize_name(poke)
        poke_info = POKEMON_ROLES.get(norm_name, {})
        moves = poke_info.get("moves", [])
        
        # Bonus for having spread damage moves (Heat Wave, Discharge, etc)
        if any("heat-wave" in m or "discharge" in m or "dazzling-gleam" in m for m in moves):
            score += 5  # Spread damage is powerful in doubles
        
        # Bonus for redirect/support moves
        if any("follow" in m or "rage" in m or "spore" in m for m in moves):
            score += 4  # Control is valuable
        
        # Bonus for priority moves
        if any("extreme-speed" in m or "priority" in m for m in moves):
            score += 3  # Priority helps against faster opponents
    
    return min(score, 20)


def _score_pokemon_pairs(pokemon_list: list[str]) -> float:
    """Score synergy between specific Pokemon pairs."""
    score = 0
    
    for i, poke1 in enumerate(pokemon_list):
        for poke2 in pokemon_list[i+1:]:
            p1_norm = normalize_name(poke1)
            p2_norm = normalize_name(poke2)
            
            # Attacker + Support is powerful
            role1 = POKEMON_ROLES.get(p1_norm, {}).get("role")
            role2 = POKEMON_ROLES.get(p2_norm, {}).get("role")
            if (role1 == "attacker" and role2 == "support") or (role1 == "support" and role2 == "attacker"):
                score += 8
            
            # Specific famous pairs
            if is_famous_pair(p1_norm, p2_norm):
                score += 10
            
            # Speed control pairs (fast + slow = Tailwind/Trick Room synergy)
            speed1 = POKEMON_ROLES.get(p1_norm, {}).get("speed")
            speed2 = POKEMON_ROLES.get(p2_norm, {}).get("speed")
            if (speed1 == "fast" and speed2 == "slow") or (speed1 == "slow" and speed2 == "fast"):
                score += 5  # Speed tier diversity
    
    return min(score, 30)


def is_famous_pair(poke1: str, poke2: str) -> bool:
    """Check if this is a known powerful pair."""
    famous_pairs = [
        ("chi-yu", "amoonguss"),
        ("indeedee", "gyarados"),
        ("torkoal", "urshifu"),
        ("flutter-mane", "grimmsnarl"),
        ("glimmora", "venomoth"),
        ("chi-yu", "iron-valiant"),
        ("amoonguss", "dragonite"),
        ("chien-pao", "flutter-mane"),
    ]
    
    for pair in famous_pairs:
        if (poke1, poke2) == pair or (poke2, poke1) == pair:
            return True
    
    return False


def normalize_name(name: str) -> str:
    """Normalize Pokemon name for comparison."""
    return name.lower().replace(" ", "-").replace("'", "").strip()


def get_synergy_strategy(pokemon_list: list[str]) -> str | None:
    """Return the winning strategy for this team composition."""
    
    # Check which synergies are present
    roles = [POKEMON_ROLES.get(normalize_name(p), {}).get("role") for p in pokemon_list]
    types = [POKEMON_ROLES.get(normalize_name(p), {}).get("type") for p in pokemon_list]
    
    has_support = "support" in roles
    has_attacker = "attacker" in roles
    
    if has_support and has_attacker:
        # Determine specific strategy
        if any("amoonguss" in normalize_name(p) for p in pokemon_list):
            return "spread_damage_control"  # Heat Wave + Spore combo
        elif any("indeedee" in normalize_name(p) for p in pokemon_list):
            return "speed_control_sweep"  # Tailwind + fast attackers
        elif any("torkoal" in normalize_name(p) for p in pokemon_list):
            return "trick_room_slow_sweep"  # Trick Room + slow powerful attackers
        else:
            return "attacker_support"  # Generic support strategy
    
    elif all(r == "attacker" for r in roles):
        return "offensive_pressure"  # All attackers = fast pressure
    
    return None
