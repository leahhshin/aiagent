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

# High-priority moves in VGC Doubles
HIGH_PRIORITY_MOVES = {
    "protect", "follow me", "trick room", "tailwind", "light screen", "reflect",
    "earthquake", "thunderbolt", "discharge", "heat wave", "blizzard",
    "hydro pump", "power whip", "close combat", "shadow ball", "flash cannon",
    "spacial rend", "blue flare", "white kyurem", "psychic", "psychic energy",
    "ally switch", "mystical fire", "heat crash", "freeze dry", "land's wrath"
}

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

        # Fallback to enhanced heuristics with counter-picking
        best_action_id = None
        best_score = -999

        for card in available_cards:
            card_name = card.get("label", "").split("(")[0].strip()
            score = 0

            # PRIORITY 1: Tier priority (S-tier always picked if available)
            meta_priority = self._get_meta_priority(card_name)
            score += meta_priority * 3  # Increased weight for tier
            
            # PRIORITY 2: Don't let opponent get strong cards
            # If opponent needs a type, pick it first (denial strategy)
            if opponent_picks:
                opponent_coverage = self._calculate_type_coverage(opponent_picks)
                card_types = set(self._get_pokemon_types(card_name))
                
                # If opponent is missing a type, prioritize filling that gap
                for card_type in card_types:
                    if card_type not in opponent_coverage:
                        score += 15  # High bonus for denying opponent coverage
            
            # PRIORITY 3: Type coverage for self
            types = self._get_pokemon_types(card_name)
            current_coverage = self._calculate_type_coverage(my_picks)
            new_coverage = current_coverage | set(types)
            coverage_gain = len(new_coverage) - len(current_coverage)
            score += coverage_gain * 10

            # PRIORITY 4: Synergy with existing team
            for existing in my_picks:
                if self._has_type_synergy(card_name, existing):
                    score += 5
            
            # PRIORITY 5: Counter opponent's picks
            if opponent_picks:
                for opp in opponent_picks:
                    opp_types = set(self._get_pokemon_types(opp))
                    opp_chart = TYPE_CHART.get(list(opp_types)[0] if opp_types else "normal", {})
                    
                    # Check if this card is super effective against opponent's Pokémon
                    if any(t in opp_chart.get("weak_to", []) for t in types):
                        score += 8  # Bonus for type advantage
            
            # Avoid duplicates - penalty for picking similar Pokémon
            if any(card_name.lower() in existing.lower() for existing in my_picks):
                score -= 50
            
            # Slight penalty for picking Pokémon already in heavy circulation
            # (heuristic: if most players have it, don't waste pick on it)
            if card_name.lower() in ["incineroar", "kyogre", "groudon"]:
                # These are likely picked by others, only take if absolutely needed
                if meta_priority >= 10:
                    score += 20  # High tier, still worth it
                else:
                    score -= 5  # Lower tier, probably already picked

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
        """
        Handle team preview - strategically choose 4 of 6 and pick leads.
        
        Strategy:
        1. Analyze opponent's 6 Pokémon
        2. Find your best 4 Pokémon for coverage
        3. Choose 2 leads with best matchups
        """
        try:
            # Parse observation
            observation = state.raw.get("observation", {})
            my_team = observation.get("my_roster", [])
            opponent_team = observation.get("opponent_roster", [])
            
            if not my_team or not opponent_team:
                return WithReasoning(state.legal_actions[0], "Team preview: missing team data")
            
            # Extract Pokémon names (remove IDs)
            my_poke_names = [p.get("species", "") for p in my_team] if isinstance(my_team, list) else []
            opp_poke_names = [p.get("species", "") for p in opponent_team] if isinstance(opponent_team, list) else []
            
            if not my_poke_names or len(my_poke_names) < 4:
                return WithReasoning(state.legal_actions[0], "Team preview: invalid team format")
            
            # Score each possible 4-pick combination
            best_score = -999
            best_4 = my_poke_names[:4]  # Default fallback
            best_leads = best_4[:2]
            
            # Try different 4-pick combinations
            from itertools import combinations
            for four_pick in combinations(range(len(my_poke_names)), 4):
                four_poke = [my_poke_names[i] for i in four_pick]
                score = self._score_team_preview(four_poke, opp_poke_names)
                
                if score > best_score:
                    best_score = score
                    best_4 = four_poke
            
            # Choose best 2 leads from the 4
            best_leads = self._choose_leads(best_4, opp_poke_names)
            
            # Build response dict
            response = {
                "type": "select_lineup",
                "bring": best_4,
                "leads": best_leads
            }
            
            return WithReasoning(response, f"Team selected: {', '.join(best_4[:2])} as leads")
        
        except Exception as e:
            print(f"⚠️  Team preview failed: {e}")
            return WithReasoning(state.legal_actions[0], "Team preview: fallback to default")
    
    def _score_team_preview(self, my_four: list[str], opponent_six: list[str]) -> float:
        """Score a 4-Pokémon team against opponent's 6."""
        my_coverage = self._calculate_type_coverage(my_four)
        opp_coverage = self._calculate_type_coverage(opponent_six)
        
        # Coverage against opponent
        type_advantage = 0
        my_types = set()
        for poke in my_four:
            my_types.update(self._get_pokemon_types(poke))
        
        # Score offensive coverage
        for my_type in my_types:
            chart = TYPE_CHART.get(my_type, {})
            super_effective = set(chart.get("super_effective_vs", []))
            if super_effective & opp_coverage:
                type_advantage += 5
        
        # Score team synergy (complementary types)
        synergy = 0
        for i, poke1 in enumerate(my_four):
            for poke2 in my_four[i+1:]:
                if self._has_type_synergy(poke1, poke2):
                    synergy += 3
        
        # Score based on meta value
        meta_value = sum(self._get_meta_priority(p) for p in my_four)
        
        return type_advantage * 2 + synergy * 1.5 + meta_value * 0.5
    
    def _choose_leads(self, my_four: list[str], opponent_six: list[str]) -> list[str]:
        """
        Choose the best 2 Pokémon as leads from the 4-pick team.
        
        Strategy:
        - Pick Pokémon with best type coverage
        - Avoid duplicate weaknesses
        - Prioritize meta-strong Pokémon
        """
        best_lead_pair = my_four[:2]
        best_score = -999
        
        from itertools import combinations
        for lead_pair in combinations(my_four, 2):
            score = 0
            
            # Avoid duplicate weaknesses
            types1 = set(self._get_pokemon_types(lead_pair[0]))
            types2 = set(self._get_pokemon_types(lead_pair[1]))
            
            # Check for type weakness overlap
            for poke1 in lead_pair:
                chart = TYPE_CHART.get(list(types1)[0] if types1 else "normal", {})
                weak_to = set(chart.get("weak_to", []))
                for poke2 in opponent_six:
                    opp_types = set(self._get_pokemon_types(poke2))
                    if opp_types & weak_to:
                        score -= 2  # Penalty for shared weakness
            
            # Bonus for meta strength
            score += sum(self._get_meta_priority(p) for p in lead_pair)
            
            if score > best_score:
                best_score = score
                best_lead_pair = list(lead_pair)
        
        return best_lead_pair

    def _handle_battle_move(self, state: GameState, context: DecisionContext) -> Any:
        """
        Handle battle move decisions - evaluate moves and switches.
        
        Strategy:
        1. Parse current field state
        2. Evaluate each legal move vs opponent team
        3. Prioritize type advantages and high-priority moves
        4. Consider switching if significantly better matchup
        """
        try:
            # Get observation
            observation = state.raw.get("observation", {})
            
            # Parse field state
            my_active = observation.get("my_active", [])  # [slot 0, slot 1]
            opponent_active = observation.get("opponent_active", [])  # [pos A, pos B]
            
            if not my_active or len(my_active) < 2:
                return WithReasoning(state.legal_actions[0], "Battle: cannot parse field state")
            
            # Evaluate legal actions
            best_score = -999
            best_action = state.legal_actions[0]  # Fallback
            
            if not state.legal_actions:
                return WithReasoning(best_action, "No legal actions available")
            
            for action in state.legal_actions:
                score = self._score_battle_action(action, observation)
                
                if score > best_score:
                    best_score = score
                    best_action = action
            
            # For now, return the action as-is (SDK will convert to dict if needed)
            reasoning = f"Battle move selected (score: {best_score:.1f})"
            return WithReasoning(best_action, reasoning)
        
        except Exception as e:
            print(f"⚠️  Battle move selection failed: {e}")
            if state.legal_actions:
                return WithReasoning(state.legal_actions[0], "Battle: fallback to default move")
            return WithReasoning(None, "Battle: no legal actions available")
    
    def _score_battle_action(self, action, observation: dict) -> float:
        """
        Score a battle action (move or switch).
        
        Scoring factors:
        - Type advantage vs opponent active Pokémon
        - Prioritization of high-value moves
        - Switching to better matchups
        """
        score = 0.0
        
        try:
            # Try to extract action info
            action_id = getattr(action, 'action_id', '')
            
            # Moves are typically action_id="move:<move_id>"
            if action_id.startswith("move:"):
                # Score based on move type and opponent matchups
                move_id = action_id.split(":", 1)[1] if ":" in action_id else ""
                
                # High-priority moves always get bonus
                move_name = getattr(action, 'label', '').lower()
                if any(high_priority in move_name 
                       for high_priority in HIGH_PRIORITY_MOVES):
                    score += 20
                
                # Estimate type advantage
                # (would need actual move data to properly score)
                score += 10  # Base move score
            
            # Switches are typically action_id="switch:<pokemon>"
            elif action_id.startswith("switch:"):
                # Switching costs turn but can be valuable for type matchup
                score += 5  # Moderate score for switches
            
            # Passes are typically action_id="pass"
            elif action_id == "pass":
                score += 1  # Only pass if forced
            
            # Add randomness to avoid always picking same action
            import random
            score += random.uniform(-2, 2)
            
            return score
        
        except Exception as e:
            print(f"⚠️  Failed to score action: {e}")
            return 0.0


def create_agent() -> PokemonLLMAgent:
    """Factory function for the agent."""
    return PokemonLLMAgent()
