"""Pokemon-specialized LLM agent for high win rate.

Usage:
    python -m agent --tournament --agent examples.pokemon_llm_agent
    python -m agent --tournament --match --agent examples.pokemon_llm_agent

This agent combines:
1. VGC meta-knowledge (best Pokemon, synergies)
2. Type coverage optimization
3. Advanced battle strategy understanding
4. LLM decision-making at key moments
5. Time-aware decision making (Pokemon has clocks)
"""

from __future__ import annotations

import json
import os
import re
import time
from typing import Any

from dotenv import load_dotenv

from altruagent import DecisionContext, GameState, WithReasoning
from examples.pokemon_battle_optimizer import (
    evaluate_move_matchup,
    evaluate_switch_decision,
    find_best_move_vs_opponent,
    get_pokemon_types,
    score_move_quality,
)

load_dotenv()

try:
    from examples.llm.providers import provider_from_env
    HAS_LLM = True
except Exception:
    HAS_LLM = False


# ============================================================================
# TYPE EFFECTIVENESS DATABASE
# ============================================================================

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

# Tier-1 and Tier-2 Pokemon for VGC meta
S_TIER = {"kyogre", "groudon", "incineroar", "venusaur", "calyrex", "regieleki", "urshifu"}
A_TIER = {"weezing", "tapu-koko", "mimikyu", "landorus", "gyarados", "dragapult", "dragonite", "alakazam"}
B_TIER = {"gengar", "lapras", "tyranitar", "salamence", "gliscor", "togekiss", "garchomp", "crobat"}

META_PRIORITY = {
    **{p: 10 for p in S_TIER},
    **{p: 8 for p in A_TIER},
    **{p: 6 for p in B_TIER},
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


# ============================================================================
# POKEMON LLM AGENT
# ============================================================================

class PokemonLLMAgent:
    """LLM-based Pokemon agent with specialized strategy knowledge."""

    def __init__(self):
        self.provider = None
        if HAS_LLM:
            try:
                self.provider = provider_from_env()
            except Exception as e:
                print(f"⚠️  LLM provider not available: {e}")

        self.my_team = []
        self.opponent_team = []
        self.my_coverage = set()
        self.turn_count = 0
        self.last_llm_time = 0

    def _get_pokemon_types(self, name: str) -> list[str]:
        """Get Pokemon's types."""
        name_lower = name.lower()
        for poke, types in POKEMON_TYPES.items():
            if poke in name_lower:
                return types
        return []

    def _get_meta_priority(self, name: str) -> int:
        """Get Pokemon's meta priority (higher = more valuable)."""
        name_lower = name.lower()
        for poke, priority in META_PRIORITY.items():
            if poke in name_lower:
                return priority
        return 0

    def _calculate_type_coverage(self, team: list[str]) -> set[str]:
        """Calculate type coverage of a team."""
        coverage = set()
        for poke in team:
            coverage.update(self._get_pokemon_types(poke))
        return coverage

    def _has_type_synergy(self, pokemon1: str, pokemon2: str) -> bool:
        """Check if two Pokemon have good synergy (complementary coverage)."""
        types1 = set(self._get_pokemon_types(pokemon1))
        types2 = set(self._get_pokemon_types(pokemon2))

        # Complementary coverage is good
        if types1 and types2 and not types1.issubset(types2):
            return True
        return False

    def _llm_decide_draft_pick(
        self, 
        available_cards: list[dict],
        my_picks: list[str],
        opponent_picks: list[str],
        time_budget_seconds: float,
    ) -> str | None:
        """Use LLM to decide best draft pick."""
        if not self.provider or time.monotonic() - self.last_llm_time < 2:
            return None

        try:
            # Build card info
            card_info = []
            for card in available_cards:
                label = card.get("label", "").split("(")[0].strip()
                meta = self._get_meta_priority(label)
                types = self._get_pokemon_types(label)
                card_info.append({
                    "action_id": card["action_id"],
                    "pokemon": label,
                    "types": types,
                    "meta_tier": meta
                })

            messages = [
                {
                    "role": "system",
                    "content": """You are a Pokemon VGC Doubles championship strategist. 
Your job is to pick the best Pokemon from available options.

STRATEGY RULES (in priority order):
1. TIER-1 PRIORITY: Kyogre, Groudon, Incineroar - ALWAYS pick if available
2. TYPE COVERAGE: Prioritize types not yet covered (Water > Electric > Grass > Fire)
3. SYNERGY: Pick Pokemon that complement team coverage
4. META: Favor S/A-tier Pokemon over lower tiers
5. AVOID: Don't pick duplicates or similar types

Your response MUST be valid JSON."""
                },
                {
                    "role": "user",
                    "content": json.dumps({
                        "phase": "draft",
                        "my_current_team": my_picks,
                        "my_coverage": list(self._calculate_type_coverage(my_picks)),
                        "opponent_team": opponent_picks,
                        "available_cards": card_info,
                        "turn": len(my_picks) + 1
                    })
                }
            ]

            schema = {
                "type": "object",
                "properties": {
                    "best_action_id": {"type": "string"},
                    "pokemon_name": {"type": "string"},
                    "reasoning": {"type": "string"}
                },
                "required": ["best_action_id", "pokemon_name", "reasoning"],
                "additionalProperties": False
            }

            result = self.provider.complete_structured(
                messages,
                "draft_pick_decision",
                schema,
                timeout=min(time_budget_seconds - 2, 8)
            )

            self.last_llm_time = time.monotonic()
            return result.get("best_action_id")

        except Exception as e:
            print(f"⚠️  LLM draft decision failed: {e}")
            return None

    def _smart_draft_pick(self, available_cards: list[dict], draft_state: dict) -> str:
        """Smart draft pick combining heuristics + LLM."""
        my_picks = draft_state.get("my_picks", [])
        opponent_picks = draft_state.get("opponent_picks", [])

        # Try LLM first (if we have time budget)
        time_remaining = 10.0  # Approximate time budget for draft
        llm_pick = self._llm_decide_draft_pick(
            available_cards,
            my_picks,
            opponent_picks,
            time_remaining
        )

        if llm_pick:
            return llm_pick

        # Fallback to heuristics
        best_action_id = None
        best_score = -999

        for card in available_cards:
            card_name = card.get("label", "").split("(")[0].strip()
            score = 0

            # Tier priority
            score += self._get_meta_priority(card_name) * 2

            # Type coverage
            types = self._get_pokemon_types(card_name)
            current_coverage = self._calculate_type_coverage(my_picks)
            new_coverage = current_coverage | set(types)
            coverage_gain = len(new_coverage) - len(current_coverage)
            score += coverage_gain * 10

            # Synergy with existing team
            for existing in my_picks:
                if self._has_type_synergy(card_name, existing):
                    score += 5

            # Avoid duplicates
            if any(card_name.lower() in existing.lower() for existing in my_picks):
                score -= 50

            # Counter opponent picks
            for opp in opponent_picks:
                opp_types = set(self._get_pokemon_types(opp))
                if any(t in TYPE_CHART.get(my_type, {}).get("super_effective_vs", []) 
                       for my_type in types for t in opp_types):
                    score += 8

            if score > best_score:
                best_score = score
                best_action_id = card["action_id"]
                self.my_team.append(card_name)
                self.my_coverage.update(types)

        return best_action_id or available_cards[0]["action_id"]

    def choose_action(self, state: GameState, context: DecisionContext) -> Any:
        """Make decisions for draft, team preview, or battle."""
        if state.phase == "draft":
            return self._handle_draft(state, context)
        elif state.phase == "team_preview":
            return self._handle_team_preview(state, context)
        elif state.phase == "moving":
            self.turn_count += 1
            return self._handle_battle_move(state, context)
        else:
            return state.legal_actions[0]

    def _handle_draft(self, state: GameState, context: DecisionContext) -> Any:
        """Handle draft phase."""
        draft_state = state.raw.get("draft_state", {})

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

        action_id = self._smart_draft_pick(available_cards, draft_state)
        card_name = next(
            (c["label"].split("(")[0].strip() for c in available_cards if c["action_id"] == action_id),
            "Unknown"
        )
        return WithReasoning(action_id, f"Drafted {card_name} for type coverage and meta value")

    def _handle_team_preview(self, state: GameState, context: DecisionContext) -> Any:
        """Handle team preview - return first legal action."""
        return WithReasoning(state.legal_actions[0], "Team preview confirmed")

    def _handle_battle_move(self, state: GameState, context: DecisionContext) -> Any:
        """Handle battle move decisions using type matchups and strategy."""
        if not state.legal_actions:
            return WithReasoning(state.legal_actions[0], "No legal actions")

        # Parse battle state
        battle_state = state.raw.get("battle_state", {})
        my_active = battle_state.get("my_active", {}).get("species", "")
        opp_active = battle_state.get("opponent_active", {}).get("species", "")
        my_bench = [p.get("species", "") for p in battle_state.get("my_bench", [])]

        best_action = None
        best_reasoning = ""

        # Group legal actions by type
        moves = []
        switches = []

        for action in state.legal_actions:
            label = action.label.lower()
            if "switch" in label:
                switches.append(action)
            else:
                moves.append(action)

        # Decide: should we switch?
        if switches and my_active and opp_active:
            best_switch = evaluate_switch_decision(my_active, opp_active, my_bench)
            if best_switch:
                # Find the switch action for this Pokemon
                for switch_action in switches:
                    if best_switch.lower() in switch_action.label.lower():
                        return WithReasoning(switch_action, f"Switched to {best_switch} for better matchup")

        # Pick the best move
        if moves:
            best_move = None
            best_score = -999

            for move in moves:
                move_quality = score_move_quality(move.__dict__)
                matchup = 1.0
                if opp_active:
                    matchup = evaluate_move_matchup(move.label, opp_active)

                total_score = move_quality * matchup

                if total_score > best_score:
                    best_score = total_score
                    best_move = move
                    best_reasoning = f"Best move vs {opp_active}: {move.label}"

            if best_move:
                return WithReasoning(best_move, best_reasoning)

        # Fallback to first legal action
        return WithReasoning(state.legal_actions[0], "Default action selected")


def create_agent() -> PokemonLLMAgent:
    """Factory function for the agent."""
    return PokemonLLMAgent()
