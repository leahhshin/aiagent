"""Pokemon battle strategy module for LLM agents.

This module provides Pokemon battle optimization that can be used by any agent.
Focus areas:
1. Type matchup evaluation
2. Priority move prediction
3. Switching strategy
4. Damage calculation
"""

from __future__ import annotations

import json
import re
from typing import Any

# Type effectiveness for calculations
TYPE_EFFECTIVENESS = {
    "normal": {"resistant_to": [], "weak_to": ["fighting"], "super_effective_vs": []},
    "fire": {"resistant_to": ["fire", "grass", "ice", "bug", "steel", "fairy"], "weak_to": ["water", "ground", "rock"], "super_effective_vs": ["grass", "ice", "bug", "steel"]},
    "water": {"resistant_to": ["steel", "fire", "water"], "weak_to": ["electric", "grass"], "super_effective_vs": ["fire", "ground", "rock"]},
    "grass": {"resistant_to": ["ground", "water", "grass"], "weak_to": ["fire", "ice", "poison", "flying", "bug"], "super_effective_vs": ["water", "ground", "rock"]},
    "electric": {"resistant_to": ["flying", "steel", "electric"], "weak_to": ["ground"], "super_effective_vs": ["water", "flying"]},
    "ice": {"resistant_to": ["ice"], "weak_to": ["fire", "fighting", "rock", "steel"], "super_effective_vs": ["grass", "flying", "ground", "dragon"]},
    "fighting": {"resistant_to": ["rock", "bug", "dark"], "weak_to": ["flying", "psychic", "fairy"], "super_effective_vs": ["normal", "ice", "rock", "dark", "steel"]},
    "poison": {"resistant_to": ["fighting", "poison", "bug", "grass"], "weak_to": ["ground", "psychic"], "super_effective_vs": ["grass", "fairy"]},
    "ground": {"resistant_to": ["poison", "rock"], "weak_to": ["water", "grass", "ice"], "super_effective_vs": ["fire", "electric", "poison", "rock", "steel"]},
    "flying": {"resistant_to": ["fighting", "bug", "grass"], "weak_to": ["electric", "ice", "rock"], "super_effective_vs": ["fighting", "bug", "grass"]},
    "psychic": {"resistant_to": ["fighting", "psychic"], "weak_to": ["bug", "ghost", "dark"], "super_effective_vs": ["fighting", "poison"]},
    "bug": {"resistant_to": ["fighting", "ground", "grass"], "weak_to": ["fire", "flying", "rock"], "super_effective_vs": ["grass", "psychic", "dark"]},
    "rock": {"resistant_to": ["normal", "flying", "poison", "fire"], "weak_to": ["water", "grass", "fighting", "ground", "steel"], "super_effective_vs": ["flying", "bug", "fire", "ice"]},
    "ghost": {"resistant_to": ["poison", "bug"], "weak_to": ["ghost", "dark"], "super_effective_vs": ["ghost", "psychic"]},
    "dragon": {"resistant_to": ["fire", "water", "grass", "electric"], "weak_to": ["ice", "dragon", "fairy"], "super_effective_vs": ["dragon"]},
    "dark": {"resistant_to": ["ghost", "dark"], "weak_to": ["fighting", "bug", "fairy"], "super_effective_vs": ["ghost", "psychic"]},
    "steel": {"resistant_to": ["normal", "flying", "rock", "bug", "steel", "grass", "psychic", "ice", "dragon", "fairy"], "weak_to": ["fire", "water", "ground"], "super_effective_vs": ["ice", "rock", "fairy"]},
    "fairy": {"resistant_to": ["fighting", "bug", "dark"], "weak_to": ["poison", "steel"], "super_effective_vs": ["fighting", "dragon", "dark"]}
}

# High-priority moves (almost always good)
HIGH_PRIORITY_MOVES = {
    "protect", "follow me", "trick room", "tailwind", "light screen", "reflect",
    "earthquake", "thunderbolt", "discharge", "heat wave", "blizzard",
    "hydro pump", "power whip", "close combat", "shadow ball"
}

# High-priority Pokemon abilities
HIGH_PRIORITY_ABILITIES = {
    "intimidate", "drought", "drizzle", "trick-room", "speed-boost",
    "competitive", "clear-body", "filter"
}

POKEMON_TYPES = {
    "kyogre": ["water"], "groudon": ["ground"], "incineroar": ["fire", "dark"],
    "venusaur": ["grass", "poison"], "calyrex": ["psychic", "grass"],
    "regieleki": ["electric"], "urshifu": ["fighting", "water"],
    "weezing": ["poison", "fairy"], "tapu-koko": ["electric", "fairy"],
    "mimikyu": ["fairy", "ghost"], "landorus": ["ground", "flying"],
    "gyarados": ["water", "flying"], "dragapult": ["dragon", "ghost"],
    "dragonite": ["dragon", "flying"], "alakazam": ["psychic"],
    "gengar": ["ghost", "poison"], "lapras": ["water", "ice"],
    "tyranitar": ["rock", "dark"], "salamence": ["dragon", "flying"],
    "gliscor": ["ground", "flying"], "togekiss": ["fairy", "flying"],
    "garchomp": ["dragon", "ground"], "crobat": ["poison", "flying"],
}


def get_pokemon_types(name: str) -> list[str]:
    """Get Pokemon's types from name."""
    if not name:
        return []
    name_lower = name.lower()
    for poke, types in POKEMON_TYPES.items():
        if poke in name_lower:
            return types
    return []


def calculate_type_matchup(attacker_type: str, defender_types: list[str]) -> float:
    """Calculate type advantage multiplier (1.5 = super effective, 0.67 = not very effective)."""
    if not attacker_type or not defender_types:
        return 1.0

    attacker_chart = TYPE_EFFECTIVENESS.get(attacker_type, {})
    
    multiplier = 1.0
    for def_type in defender_types:
        if def_type in attacker_chart.get("super_effective_vs", []):
            multiplier *= 1.5
        elif def_type in attacker_chart.get("weak_to", []):
            multiplier *= 0.67

    return multiplier


def evaluate_move_matchup(move_name: str, defender_name: str) -> float:
    """Evaluate how good a move is against a Pokemon (0.0 to 1.5+)."""
    if not move_name or not defender_name:
        return 1.0

    # Extract move type from common move names
    move_type_map = {
        "fire": ["flamethrower", "heat wave", "fire punch", "incinerate"],
        "water": ["hydro pump", "surf", "aqua jet", "waterfall"],
        "electric": ["thunderbolt", "discharge", "electric terrain"],
        "grass": ["power whip", "leaf storm", "grassy terrain"],
        "ice": ["blizzard", "ice beam", "icy wind"],
        "fighting": ["close combat", "dynamic punch", "focus blast"],
        "poison": ["poison powder", "toxic", "sludge wave"],
        "ground": ["earthquake", "earth power", "sandy terrain"],
        "flying": ["aerial ace", "air slash"],
        "psychic": ["psychic", "psyshock", "trick"],
        "bug": ["x-scissor", "u-turn"],
        "rock": ["rock slide", "stone edge"],
        "ghost": ["shadow ball", "phantom force"],
        "dragon": ["draco meteor", "dragon claw"],
        "dark": ["dark pulse", "sucker punch"],
        "steel": ["flash cannon", "iron head"],
        "fairy": ["dazzling gleam", "moonblast"],
    }

    move_type = "normal"
    for mtype, moves in move_type_map.items():
        if any(m in move_name.lower() for m in moves):
            move_type = mtype
            break

    defender_types = get_pokemon_types(defender_name)
    return calculate_type_matchup(move_type, defender_types)


def score_move_quality(move: dict) -> float:
    """Score a move's inherent quality (independent of matchup)."""
    name = move.get("label", "").lower()
    score = 1.0

    # Priority moves
    if any(keyword in name for keyword in HIGH_PRIORITY_MOVES):
        score += 2.0

    # Defensive moves
    if any(keyword in name for keyword in ["protect", "follow me", "light screen", "reflect"]):
        score += 1.5

    # Speed setup moves
    if any(keyword in name for keyword in ["tailwind", "trick room"]):
        score += 1.0

    # Power moves
    if "100" in name or "90" in name:
        score += 0.5

    return score


def find_best_move_vs_opponent(
    legal_moves: list[dict],
    my_pokemon: str,
    opponent_pokemon: str,
    provider=None
) -> str | None:
    """
    Find the best move to use against opponent's Pokemon.
    
    Uses heuristic scoring, optionally with LLM verification.
    Returns the action_id of the best move, or None to use first legal move.
    """
    if not legal_moves:
        return None

    best_move = None
    best_score = -999

    for move in legal_moves:
        # Base quality of the move
        move_quality = score_move_quality(move)

        # Matchup against opponent
        matchup = evaluate_move_matchup(move.get("label", ""), opponent_pokemon)

        # Combined score
        total_score = move_quality * matchup

        if total_score > best_score:
            best_score = total_score
            best_move = move

    if best_move:
        return best_move["action_id"]

    return legal_moves[0]["action_id"] if legal_moves else None


def evaluate_switch_decision(
    my_active: str,
    opponent_active: str,
    my_bench: list[str],
    provider=None
) -> str | None:
    """
    Evaluate whether to switch and who to switch to.
    
    Returns the name of best Pokemon to switch to, or None to stay.
    Uses type matchups and strategic positioning.
    """
    if not my_bench:
        return None

    my_types = get_pokemon_types(my_active)
    opp_types = get_pokemon_types(opponent_active)

    if not opp_types:
        return None

    # Evaluate staying vs switching
    stay_score = 1.0
    for my_t in my_types:
        # Does my_active resist opponent?
        my_chart = TYPE_EFFECTIVENESS.get(my_t, {})
        if any(ot in my_chart.get("resistant_to", []) for ot in opp_types):
            stay_score += 0.5
        # Is my_active weak to opponent?
        if any(ot in my_chart.get("weak_to", []) for ot in opp_types):
            stay_score -= 1.0

    # Evaluate best switch-in
    best_switch = None
    best_switch_score = stay_score

    for bench_poke in my_bench:
        bench_types = get_pokemon_types(bench_poke)
        switch_score = 1.0

        for bt in bench_types:
            # Does bench_poke resist opponent?
            bench_chart = TYPE_EFFECTIVENESS.get(bt, {})
            if any(ot in bench_chart.get("resistant_to", []) for ot in opp_types):
                switch_score += 1.0
            # Is bench_poke weak to opponent?
            if any(ot in bench_chart.get("weak_to", []) for ot in opp_types):
                switch_score -= 0.5

        if switch_score > best_switch_score:
            best_switch_score = switch_score
            best_switch = bench_poke

    return best_switch
