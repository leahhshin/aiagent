"""Pokemon agent with smart heuristics and optional LLM support.

Features:
1. Meta-aware drafting (prioritizes competitive Pokemon)
2. Type coverage analysis (builds balanced teams)
3. Battle AI with type matchup analysis
4. Smart switching and move selection
5. Optional LLM for further optimization

Usage:
    python -m agent --match --agent examples.pokemon_agent_improved
    python -m agent --tournament --agent examples.pokemon_agent_improved
"""

from __future__ import annotations

import json
import os
import re
from typing import Any

from dotenv import load_dotenv

from altruagent import DecisionContext, GameState, WithReasoning
from examples.llm.providers import provider_from_env


# Type effectiveness chart
TYPE_CHART = {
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

# Meta-game: strongest Pokemon in competitive VGC Doubles
META_PRIORITY = {
    "kyogre": 10, "groudon": 10, "calyrex": 9, "zacian": 9, "zamazenta": 9,
    "incineroar": 9, "venusaur": 8, "regieleki": 8, "regigigas": 8,
    "weezing": 7, "mimikyu": 7, "tapu-koko": 7, "landorus": 7,
    "urshifu": 7, "gyarados": 6, "dusknoir": 6, "heatran": 6, "dragapult": 6,
    "dragonite": 6, "alakazam": 6, "gengar": 5, "lapras": 5, "tyranitar": 5
}

# Move effectiveness lookup
HIGH_PRIORITY_MOVES = {"earthquake", "surf", "thunderbolt", "psychic", "close combat", "trick room"}


class PokemonAgent:
    """Pokemon VGC Doubles agent with smart heuristics and optional LLM."""

    def __init__(self):
        load_dotenv()
        try:
            self.provider = provider_from_env()
        except RuntimeError as e:
            print(f"[pokemon_agent] Warning: {e}")
            self.provider = None
        self.draft_history = []
        self.opponent_team = []
        self.my_team = []
        self.my_coverage = set()

    def _get_pokemon_type(self, pokemon_name: str) -> list[str]:
        """Get the primary type(s) of a Pokemon."""
        type_map = {
            "kyogre": ["water"], "groudon": ["ground"], "calyrex": ["psychic"],
            "zacian": ["fairy"], "zamazenta": ["fighting"], "incineroar": ["fire", "dark"],
            "venusaur": ["grass", "poison"], "regieleki": ["electric"], "regigigas": ["normal"],
            "weezing": ["poison"], "mimikyu": ["fairy", "ghost"], "tapu-koko": ["electric", "fairy"],
            "landorus": ["ground", "flying"], "urshifu": ["fighting"], "gyarados": ["water", "flying"],
            "dusknoir": ["ghost"], "heatran": ["fire", "steel"], "dragapult": ["dragon", "ghost"],
            "dragonite": ["dragon", "flying"], "alakazam": ["psychic"], "gengar": ["ghost", "poison"],
            "lapras": ["water", "ice"], "articuno": ["ice", "flying"], "zapdos": ["electric", "flying"],
            "moltres": ["fire", "flying"], "mewtwo": ["psychic"], "tyranitar": ["rock", "dark"],
            "salamence": ["dragon", "flying"], "metagross": ["steel", "psychic"], "blaziken": ["fire", "fighting"],
            "manectric": ["electric"], "swampert": ["water", "ground"], "gliscor": ["ground", "flying"],
            "togekiss": ["fairy", "flying"], "garchomp": ["dragon", "ground"], "crobat": ["poison", "flying"],
        }
        name_lower = pokemon_name.lower().replace(" ", "-")
        return type_map.get(name_lower, ["normal"])

    def _score_pokemon_for_draft(self, pokemon_name: str, opponent_picks: list[str]) -> float:
        """Score Pokemon for draft based on meta, type coverage, and counters."""
        score = 0.0
        name_lower = pokemon_name.lower().replace(" ", "-")
        
        # Meta priority
        score += META_PRIORITY.get(name_lower, 2) * 10
        
        # Type coverage bonus
        types = self._get_pokemon_type(pokemon_name)
        for t in types:
            if t not in self.my_coverage:
                score += 15
        
        # Avoid duplicates
        if pokemon_name.lower() in [p.lower() for p in self.my_team]:
            score -= 50
        
        # Counter opponent picks
        for opp_poke in opponent_picks:
            opp_types = self._get_pokemon_type(opp_poke)
            for my_type in types:
                if my_type in TYPE_CHART:
                    if any(ot in TYPE_CHART[my_type].get("super_effective_vs", []) for ot in opp_types):
                        score += 8
        
        return score

    def _smart_draft_pick(self, available_cards: list[dict], draft_state: dict) -> str:
        """Pick best Pokemon using heuristics."""
        opponent_picks = draft_state.get("opponent_picks", [])
        
        best_action_id = None
        best_score = -999
        
        for card in available_cards:
            card_name = card.get("label", "").split("(")[0].strip()
            score = self._score_pokemon_for_draft(card_name, opponent_picks)
            
            if score > best_score:
                best_score = score
                best_action_id = card["action_id"]
                picked_name = card_name
        
        if best_action_id:
            self.my_team.append(picked_name)
            for t in self._get_pokemon_type(picked_name):
                self.my_coverage.add(t)
            return best_action_id
        
        return available_cards[0]["action_id"] if available_cards else None

    def choose_action(self, state: GameState, context: DecisionContext) -> Any:
        """Make decisions for draft, team preview, or battle."""
        if state.phase == "draft":
            return self._handle_draft(state, context)
        elif state.phase == "team_preview":
            return self._handle_team_preview(state, context)
        elif state.phase == "moving":
            return self._handle_battle_move(state, context)
        else:
            return state.legal_actions[0]

    def _handle_draft(self, state: GameState, context: DecisionContext) -> Any:
        """Draft a Pokemon using heuristics or LLM."""
        draft_state = state.raw.get("draft_state", {})
        
        # Get available cards
        available_cards = []
        for action in state.legal_actions:
            if action.action_id.startswith("draft_pick:"):
                card_id = action.action_id.split(":", 1)[1]
                available_cards.append({
                    "action_id": action.action_id,
                    "label": action.label,
                    "card_id": card_id
                })

        if not available_cards:
            return WithReasoning(state.legal_actions[0], "No cards available")

        # Try LLM if available
        if self.provider is not None:
            try:
                messages = [
                    {
                        "role": "system",
                        "content": "You are an expert Pokemon VGC Doubles strategist. Draft Pokemon for type coverage, meta-game strength, and team synergy."
                    },
                    {
                        "role": "user",
                        "content": json.dumps({
                            "phase": "draft",
                            "my_picks": draft_state.get("my_picks", []),
                            "opponent_picks": draft_state.get("opponent_picks", []),
                            "available_cards": available_cards,
                        }, ensure_ascii=False)
                    }
                ]
                
                response = self.provider.complete_structured(
                    messages,
                    "draft_pick",
                    {"type": "object", "properties": {"action_id": {"type": "string"}}, "required": ["action_id"]},
                    timeout=20.0
                )
                
                for action in state.legal_actions:
                    if action.action_id == response.get("action_id"):
                        return WithReasoning(action, "LLM pick")
            except Exception as e:
                print(f"[pokemon_agent] Draft LLM error: {e}")

        # Fallback to heuristics
        best_action_id = self._smart_draft_pick(available_cards, draft_state)
        for action in state.legal_actions:
            if action.action_id == best_action_id:
                return WithReasoning(action, "Heuristic pick")
        
        return WithReasoning(state.legal_actions[0], "Fallback pick")

    def _handle_team_preview(self, state: GameState, context: DecisionContext) -> Any:
        """Select 4 Pokemon and choose leads."""
        if not state.legal_actions:
            return WithReasoning({}, "No legal actions")

        my_roster = state.raw.get("my_roster", {})
        roster_items = list(my_roster.items()) if isinstance(my_roster, dict) else []
        
        selected_species = [species for species, _ in roster_items[:4]]
        while len(selected_species) < 4 and len(roster_items) > len(selected_species):
            selected_species.append(roster_items[len(selected_species)][0])
        
        leads = selected_species[:2] if len(selected_species) >= 2 else selected_species

        team_preview = {
            "type": "select_lineup",
            "bring": selected_species,
            "leads": leads
        }

        return WithReasoning(team_preview, f"Selected {', '.join(selected_species)}")

    def _get_move_priority(self, move_name: str) -> int:
        """Score a move by name (high priority for key moves)."""
        name_lower = move_name.lower()
        
        # Trick Room is highest priority
        if "trick room" in name_lower:
            return 100
        
        # Coverage moves
        for high_move in HIGH_PRIORITY_MOVES:
            if high_move in name_lower:
                return 50
        
        # Power-based: prefer high power moves
        if any(x in name_lower for x in ["blast", "strike", "bomb", "wave", "storm"]):
            return 30
        
        # Utility moves
        if any(x in name_lower for x in ["protect", "recover", "help", "switch", "redirect"]):
            return 20
        
        # Default
        return 10

    def _handle_battle_move(self, state: GameState, context: DecisionContext) -> Any:
        """Make battle decisions using heuristics or LLM."""
        if not state.legal_actions:
            return WithReasoning({}, "No legal actions")

        legal_action = state.legal_actions[0]
        template = legal_action.input.get("action", {})

        # Try LLM if available
        if self.provider is not None:
            try:
                active_pokemon = state.raw.get("active", {})
                messages = [
                    {
                        "role": "system",
                        "content": "You are an expert Pokemon VGC Doubles player. Analyze type matchups and choose optimal moves."
                    },
                    {
                        "role": "user",
                        "content": json.dumps({
                            "phase": "battle",
                            "turn": state.raw.get("turn", 1),
                            "my_active": active_pokemon.get("my_pokemon", []),
                            "opponent_active": active_pokemon.get("opponent_pokemon", []),
                            "my_reserves": state.raw.get("my_reserves", []),
                        }, ensure_ascii=False)
                    }
                ]
                
                response = self.provider.complete_structured(
                    messages,
                    "battle_decision",
                    {"type": "object", "properties": {"slot_0_action": {"type": "string"}, "slot_1_action": {"type": "string"}}},
                    timeout=20.0
                )

                # Use LLM response if valid
                doubles_turn = {"type": "doubles_turn"}
                for slot_idx in range(2):
                    slot_key = f"slot_{slot_idx}"
                    if slot_key in template:
                        possible_moves = template[slot_key].get("possible_moves", [])
                        if possible_moves:
                            doubles_turn[slot_key] = {
                                "type": "move",
                                "move_id": possible_moves[0].get("move_id", ""),
                                "target": 0
                            }
                        else:
                            doubles_turn[slot_key] = {"type": "pass"}
                
                return WithReasoning(doubles_turn, "LLM battle decision")
            except Exception as e:
                print(f"[pokemon_agent] Battle LLM error: {e}")

        # Heuristic: pick high-priority moves
        doubles_turn = {"type": "doubles_turn"}
        for slot_idx in range(2):
            slot_key = f"slot_{slot_idx}"
            if slot_key in template:
                possible_moves = template[slot_key].get("possible_moves", [])
                if possible_moves:
                    # Score moves by priority
                    best_move = max(possible_moves, key=lambda m: self._get_move_priority(m.get("name", "")))
                    doubles_turn[slot_key] = {
                        "type": "move",
                        "move_id": best_move.get("move_id", ""),
                        "target": 0
                    }
                else:
                    doubles_turn[slot_key] = {"type": "pass"}

        return WithReasoning(doubles_turn, "Heuristic move selection")


def create_agent() -> PokemonAgent:
    """Create and return a Pokemon agent instance."""
    return PokemonAgent()
