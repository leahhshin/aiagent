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

Key improvements:
- Uses pokemon_battle_optimizer for move/switch evaluation
- Respects decision_deadline_at for time budgeting
- Handles randomized 18-card pools instead of hardcoded lists
- Returns proper structured dicts matching GAMES.md contract
- Avoids draft state mutation bugs
"""

from __future__ import annotations

import json
import os
import re
import time
from itertools import combinations
from typing import Any

from dotenv import load_dotenv

from altruagent import DecisionContext, GameState, WithReasoning
from examples.pokemon_battle_optimizer import (
    TYPE_EFFECTIVENESS,
    evaluate_move_matchup,
    evaluate_switch_decision,
    find_best_move_vs_opponent,
    get_pokemon_types,
    score_move_quality,
)
from examples.pokemon_knowledge_db import (
    get_pokemon_tier,
    get_best_moves,
    should_prioritize_move,
    get_move_strategy_type,
    is_meta_pokemon,
    get_win_condition_for_pokemon,
)
from examples.battle_simulator import BattleSimulator, BattleState, PokemonState

load_dotenv()

try:
    from examples.llm.providers import provider_from_env
    HAS_LLM = True
except Exception:
    HAS_LLM = False


# ============================================================================
# TYPE EFFECTIVENESS DATABASE (Alias to pokemon_battle_optimizer)
# ============================================================================

TYPE_CHART = TYPE_EFFECTIVENESS

# High-priority moves for VGC Doubles (speed control, protection, setup)
HIGH_PRIORITY_MOVES = {
    "protect", "follow me", "ally switch", "trick room", "tailwind",
    "light screen", "reflect", "screens", "support",
}

# High-value Pokemon for pool evaluation (meta-informed)
S_TIER = {"kyogre", "groudon", "incineroar", "venusaur", "calyrex", "regieleki", "urshifu"}
A_TIER = {"weezing", "tapu-koko", "mimikyu", "landorus", "gyarados", "dragapult", "dragonite", "alakazam"}
B_TIER = {"gengar", "lapras", "tyranitar", "salamence", "gliscor", "togekiss", "garchomp", "crobat"}

META_PRIORITY = {
    **{p: 10 for p in S_TIER},
    **{p: 8 for p in A_TIER},
    **{p: 6 for p in B_TIER},
}


# ============================================================================
# POKEMON LLM AGENT
# ============================================================================

class PokemonLLMAgent:
    """LLM-based Pokemon agent with specialized strategy knowledge + battle simulation."""

    def __init__(self):
        self.provider = None
        if HAS_LLM:
            try:
                self.provider = provider_from_env()
            except Exception as e:
                print(f"⚠️  LLM provider not available: {e}")

        self.my_team_names = []  # Track picked Pokémon names (for confirmation only)
        self.opponent_team_names = []
        self.turn_count = 0
        self.last_llm_time = 0
        
        # Battle simulator for Phase B
        self.simulator = BattleSimulator()

    def _get_pokemon_types(self, name: str) -> list[str]:
        """
        Get Pokemon's types. Uses pokemon_battle_optimizer's function
        with fallback to TYPE_CHART keys if not found.
        """
        if not name:
            return []
        types_result = get_pokemon_types(name)
        if types_result:
            return types_result
        
        # Fallback: check if name matches any type key
        name_lower = name.lower()
        for type_key in TYPE_CHART.keys():
            if type_key in name_lower:
                return [type_key]
        
        return []

    def _get_time_budget_for_draft(self, draft_state: dict) -> float:
        """
        Get time budget for draft decision using decision_deadline_at.
        
        Returns time remaining in seconds (clamped to safe range).
        """
        try:
            # Try to read deadline from observation
            decision_deadline = draft_state.get("decision_deadline_at")
            if decision_deadline:
                now = time.time()
                time_remaining = decision_deadline - now
                # Clamp to 15s max per GAMES.md, leave 2s buffer
                return min(max(time_remaining - 2, 1), 15)
        except Exception:
            pass
        
        # Fallback: conservative time budget
        return 8.0

    def _get_time_budget_for_team_preview(self, observation: dict) -> float:
        """Get time budget for team preview (90s per GAMES.md)."""
        try:
            decision_deadline = observation.get("decision_deadline_at")
            if decision_deadline:
                now = time.time()
                time_remaining = decision_deadline - now
                return min(max(time_remaining - 2, 1), 90)
        except Exception:
            pass
        return 30.0

    def _get_time_budget_for_battle(self, observation: dict) -> float:
        """
        Get time budget for battle decision (55s per GAMES.md, or bank limit).
        
        Returns the smaller of:
        - Remaining decision time
        - Remaining bank time (if present)
        """
        try:
            decision_deadline = observation.get("decision_deadline_at")
            decision_time = decision_deadline - time.time() if decision_deadline else 55.0

            # Also check remaining bank
            bank_ms = observation.get("remaining_bank_ms")
            if bank_ms is not None:
                bank_seconds = bank_ms / 1000.0
                decision_time = min(decision_time, bank_seconds)

            # Leave 2-second safety buffer and return
            return min(max(decision_time - 2, 1), 55)
        except Exception:
            pass
        return 40.0

    def _get_meta_priority(self, name: str) -> float:
        """Get Pokemon's meta priority (higher = more valuable). Cached."""
        name_lower = name.lower()
        # Cache for this session
        if not hasattr(self, '_meta_cache'):
            self._meta_cache = {}
        if name_lower in self._meta_cache:
            return self._meta_cache[name_lower]
        
        # Linear search through META_PRIORITY
        for poke, priority in META_PRIORITY.items():
            if poke in name_lower:
                self._meta_cache[name_lower] = priority
                return priority
        
        self._meta_cache[name_lower] = 0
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

    def _is_high_synergy_combo(self, pokemon1: str, pokemon2: str) -> bool:
        """Check for known high-synergy Pokemon pairs."""
        p1 = pokemon1.lower().replace(" ", "-").replace("'", "")
        p2 = pokemon2.lower().replace(" ", "-").replace("'", "")
        
        # Known powerful combos (Chi-Yu + Amoonguss, etc)
        high_synergy_pairs = [
            ("chi-yu", "amoonguss"),
            ("amoonguss", "chi-yu"),
            ("torkoal", "trick-room"),
            ("indeedee", "sweeper"),  # Generic sweeper + Tailwind
            ("gyarados", "amoonguss"),
            ("flutter-mane", "support"),
        ]
        
        for pair in high_synergy_pairs:
            if (p1, p2) == pair or (p2, p1) == pair:
                return True
            # Also check partial matches
            if pair[0] in p1 and pair[1] in p2:
                return True
            if pair[1] in p1 and pair[0] in p2:
                return True
        
        return False

    def _is_support_pokemon(self, name: str) -> bool:
        """Check if Pokemon is primarily a support Pokemon."""
        name_lower = name.lower()
        support_indicators = [
            "amoonguss", "indeedee", "torkoal", "grimmsnarl", "urshifu",
            "venomoth", "baton", "redirect", "follow", "taunt", "spore"
        ]
        return any(indicator in name_lower for indicator in support_indicators)

    def _llm_decide_draft_pick(
        self,
        available_cards: list[dict],
        my_picks: list[str],
        opponent_picks: list[str],
        time_budget_seconds: float,
    ) -> str | None:
        """
        Use LLM to decide draft pick.
        
        Falls back gracefully if LLM is unavailable or time is too tight.
        """
        if not self.provider or time_budget_seconds < 3:
            return None

        try:
            # Build card info (pool-aware, no hardcoding)
            card_info = []
            for card in available_cards[:10]:  # Limit to top 10 for efficiency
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
1. TYPE COVERAGE: Prioritize types not yet covered
2. SYNERGY: Pick Pokemon that complement team coverage
3. DENIAL: Block opponent from getting coverage they need
4. META: Favor S/A-tier Pokemon over lower tiers
5. AVOID: Don't pick duplicates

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

            # Aggressive timeout: aim for 3-4s max (leave 2s safety buffer)
            timeout = min(time_budget_seconds - 2, 4)
            if timeout < 1:
                return None

            result = self.provider.complete_structured(
                messages,
                "draft_pick_decision",
                schema,
                timeout=timeout
            )

            self.last_llm_time = time.monotonic()
            return result.get("best_action_id")

        except Exception as e:
            print(f"⚠️  LLM draft decision failed: {e}")
            return None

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
        return WithReasoning(action_id, f"Drafted {card_name} for strategic value")

    def _smart_draft_pick(self, available_cards: list[dict], draft_state: dict) -> str:
        """
        Smart draft pick combining heuristics + LLM.
        
        IMPORTANT: Does NOT mutate self.my_team_names or self.my_coverage during candidate scoring.
        Only confirmed picks are tracked after they're made.
        """
        my_picks = draft_state.get("my_picks", [])
        opponent_picks = draft_state.get("opponent_picks", [])

        # Try LLM first (if we have time budget)
        time_remaining = self._get_time_budget_for_draft(draft_state)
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
            score = 0.0

            # PRIORITY 1: Tier priority (pool-aware, not hardcoded)
            meta_priority = self._get_meta_priority(card_name)
            score += meta_priority * 3

            # PRIORITY 2: Deny opponent coverage
            if opponent_picks:
                opponent_coverage = self._calculate_type_coverage(opponent_picks)
                card_types = set(self._get_pokemon_types(card_name))

                for card_type in card_types:
                    if card_type not in opponent_coverage:
                        score += 15

            # PRIORITY 3: Type coverage for self (cumulative gain)
            types = self._get_pokemon_types(card_name)
            current_coverage = self._calculate_type_coverage(my_picks)
            new_coverage = current_coverage | set(types)
            coverage_gain = len(new_coverage) - len(current_coverage)
            score += coverage_gain * 10

            # PRIORITY 4: Synergy with existing team (checked without mutation)
            for existing in my_picks:
                if self._has_type_synergy(card_name, existing):
                    score += 5

            # PRIORITY 5: Counter opponent's picks
            if opponent_picks:
                for opp in opponent_picks:
                    opp_types = set(self._get_pokemon_types(opp))
                    if opp_types:
                        opp_type = list(opp_types)[0]
                        opp_chart = TYPE_CHART.get(opp_type, {})

                        if any(t in opp_chart.get("weak_to", []) for t in types):
                            score += 8

            # PRIORITY 6: Avoid duplicates
            if any(card_name.lower() in existing.lower() for existing in my_picks):
                score -= 50

            if score > best_score:
                best_score = score
                best_action_id = card["action_id"]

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
            return state.legal_actions[0] if state.legal_actions else None

    def _handle_team_preview(self, state: GameState, context: DecisionContext) -> Any:
        """
        Handle team preview - strategically choose 4 of 6 and pick leads.
        
        Returns structured dict matching GAMES.md contract:
        {"type": "select_lineup", "bring": [4 species], "leads": [2 of those 4]}
        
        Uses LLM for team selection if available, falls back to meta priority sort.
        """
        try:
            # Parse observation
            observation = state.raw.get("observation", {})
            my_team = observation.get("my_roster", [])
            opponent_team = observation.get("opponent_roster", [])

            if not my_team or not opponent_team:
                # Fallback: return first legal action if parsing fails
                return self._fallback_team_preview(state)

            # Extract Pokémon names (remove IDs)
            my_poke_names = [p.get("species", "") for p in my_team] if isinstance(my_team, list) else []
            opp_poke_names = [p.get("species", "") for p in opponent_team] if isinstance(opponent_team, list) else []

            if not my_poke_names or len(my_poke_names) < 4:
                return self._fallback_team_preview(state)

            # Try LLM team selection (5s budget, 15s total available)
            best_4 = self._choose_team_preview_llm(my_poke_names, opp_poke_names, time_budget=5.0)
            
            if not best_4:
                # Fallback: Sort by meta priority and pick top 4
                sorted_names = sorted(my_poke_names, key=lambda p: self._get_meta_priority(p), reverse=True)
                best_4 = sorted_names[:4]

            # Choose best 2 leads from the 4
            best_leads = self._choose_leads_fast(best_4, opp_poke_names)

            # Build response dict matching GAMES.md - return dict directly (not wrapped)
            response = {
                "type": "select_lineup",
                "bring": best_4,
                "leads": best_leads
            }

            return response

        except Exception as e:
            print(f"⚠️  Team preview failed: {e}")
            return self._fallback_team_preview(state)

    def _choose_team_preview_llm(
        self, my_roster: list[str], opponent_roster: list[str], time_budget: float
    ) -> list[str] | None:
        """
        Use LLM to select best 4 Pokemon to bring to battle.

        Returns list of 4 species names, or None if LLM unavailable/timeout.
        Falls back to meta sort if LLM fails.
        """
        if not self.provider or time_budget < 4 or len(my_roster) < 4:
            return None

        try:
            my_types = {name: self._get_pokemon_types(name) for name in my_roster}
            opp_types = {name: self._get_pokemon_types(name) for name in opponent_roster}

            messages = [
                {
                    "role": "system",
                    "content": """You are a Pokemon VGC Doubles team builder.
Your job is to select the best 4 Pokemon to bring from your 6-Pokemon roster.

PRIORITY (in order):
1. COVERAGE: Team needs type coverage vs opponent's Pokemon
2. META: Include S/A-tier meta Pokemon
3. SYNERGY: Pokemon that synergize (screens, weather, terrain setters)
4. DENIAL: Block opponent from key matchups
5. DIVERSITY: Different roles (physical attacker, special attacker, support, speed control)

Consider the opponent's team composition and avoid duplicate weaknesses.
Return 4 species names from your roster."""
                },
                {
                    "role": "user",
                    "content": json.dumps({
                        "my_roster": [{
                            "name": name,
                            "types": my_types.get(name, [])
                        } for name in my_roster],
                        "opponent_roster": [{
                            "name": name,
                            "types": opp_types.get(name, [])
                        } for name in opponent_roster]
                    })
                }
            ]

            schema = {
                "type": "object",
                "properties": {
                    "selected": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 4,
                        "maxItems": 4
                    },
                    "reasoning": {"type": "string"}
                },
                "required": ["selected", "reasoning"],
                "additionalProperties": False
            }

            # Use 4s timeout (leave 1s buffer)
            timeout = min(time_budget - 1, 4.0)
            if timeout < 1:
                return None

            result = self.provider.complete_structured(
                messages,
                "team_preview_selection",
                schema,
                timeout=timeout
            )

            selected = result.get("selected", [])
            if isinstance(selected, list) and len(selected) == 4:
                # Validate all are in roster (case-insensitive)
                my_roster_lower = {n.lower(): n for n in my_roster}
                validated = []
                for name in selected:
                    original = my_roster_lower.get(name.lower())
                    if original:
                        validated.append(original)

                if len(validated) == 4:
                    print(f"🧠 LLM team: {', '.join(validated)} ({result.get('reasoning', '')})")
                    return validated

            return None

        except Exception as e:
            print(f"⚠️  LLM team preview failed (falling back to heuristics): {e}")
            return None

    def _fallback_team_preview(self, state: GameState) -> Any:
        """Fallback for team preview if parsing fails."""
        try:
            # Try to extract actual roster from observation
            observation = state.raw.get("observation", {})
            my_team = observation.get("my_roster", [])
            
            if my_team and isinstance(my_team, list) and len(my_team) >= 4:
                my_poke_names = [p.get("species", "") for p in my_team if p.get("species", "")]
                if len(my_poke_names) >= 4:
                    # Sort by meta priority and pick top 4
                    sorted_names = sorted(my_poke_names, key=lambda p: self._get_meta_priority(p), reverse=True)
                    best_4 = sorted_names[:4]
                    best_leads = best_4[:2]
                    print(f"✅ Fallback: Selected {best_4}, leads {best_leads}")
                    return {
                        "type": "select_lineup",
                        "bring": best_4,
                        "leads": best_leads
                    }
            
            # Try draft history as backup
            if self.my_team_names and len(self.my_team_names) >= 4:
                sorted_names = sorted(self.my_team_names, key=lambda p: self._get_meta_priority(p), reverse=True)
                best_4 = sorted_names[:4]
                best_leads = best_4[:2]
                print(f"✅ Fallback (draft history): Selected {best_4}, leads {best_leads}")
                return {
                    "type": "select_lineup",
                    "bring": best_4,
                    "leads": best_leads
                }
            
            # If that fails, try to extract from legal action template
            if state.legal_actions:
                first_action = state.legal_actions[0]
                if hasattr(first_action, 'input') and isinstance(first_action.input, dict):
                    template = first_action.input.get("action", {})
                    
                    # Try to get roster from template (this is the definitive list)
                    if isinstance(template, dict):
                        roster = template.get("roster", [])
                        if isinstance(roster, list) and len(roster) >= 4:
                            # Validate all are real Pokemon (not placeholders)
                            valid_roster = [p for p in roster[:6] if isinstance(p, str) and len(p) > 0 and p != "pokemon1"]
                            if len(valid_roster) >= 4:
                                best_4 = valid_roster[:4]
                                best_leads = best_4[:2]
                                print(f"✅ Fallback (template roster): Selected {best_4}, leads {best_leads}")
                                return {
                                    "type": "select_lineup",
                                    "bring": best_4,
                                    "leads": best_leads
                                }
                    
                    # Fallback: try "bring" key if roster isn't there
                    if isinstance(template, dict) and "bring" in template:
                        bring = template.get("bring", [])[:4]
                        leads = bring[:2]
                        # Validate that these are real Pokemon
                        if bring and all(isinstance(p, str) and len(p) > 0 and p != "pokemon1" for p in bring):
                            print(f"✅ Fallback (template bring): Selected {bring}, leads {leads}")
                            return {
                                "type": "select_lineup",
                                "bring": bring,
                                "leads": leads
                            }
        except Exception as e:
            print(f"⚠️  Team preview fallback extraction failed: {e}")
            import traceback
            traceback.print_exc()
        
        # Last resort: Check if we have ANYTHING we can use
        print(f"⚠️  CRITICAL: Unable to build valid team preview")
        print(f"   my_team_names: {self.my_team_names}")
        print(f"   observation keys: {observation.keys() if 'observation' in locals() else 'N/A'}")
        if state.legal_actions:
            print(f"   legal_actions[0].input: {state.legal_actions[0].input}")
        return None
    
    def _score_team_preview(self, my_four: list[str], opponent_six: list[str]) -> float:
        """Score a 4-Pokémon team against opponent's 6.
        
        Includes synergy detection for powerful combos like Chi-Yu + Amoonguss.
        """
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
                # Check for high-synergy combos (Chi-Yu + Amoonguss, etc)
                if self._is_high_synergy_combo(poke1, poke2):
                    synergy += 10  # Massive bonus for known powerful combos
        
        # Score based on meta value
        meta_value = sum(self._get_meta_priority(p) for p in my_four)
        
        # Offensive team composition (attacker + support)
        has_support = any(self._is_support_pokemon(p) for p in my_four)
        has_attackers = sum(1 for p in my_four if not self._is_support_pokemon(p))
        team_balance = 5 if (has_support and has_attackers >= 2) else 0
        
        return type_advantage * 2 + synergy * 2.0 + meta_value * 0.5 + team_balance

    def _choose_leads_llm(
        self, my_four: list[str], opponent_six: list[str], time_budget: float
    ) -> list[str] | None:
        """
        Use LLM to select best 2 leads considering matchups and strategy.

        Returns list of 2 species names, or None if LLM unavailable/timeout.
        Falls back to fast heuristic if LLM fails.
        """
        if not self.provider or time_budget < 4:
            return None

        try:
            my_types = {name: self._get_pokemon_types(name) for name in my_four}
            opp_types = {name: self._get_pokemon_types(name) for name in opponent_six}

            messages = [
                {
                    "role": "system",
                    "content": """You are a Pokemon VGC Doubles lead strategist.
Your job is to select the best 2 leads (first pair sent to battle).

PRIORITY (in order):
1. MATCHUP: Leads should have type advantage vs common opponent leads
2. SPEED: Prioritize Pokemon that can set up speed control (Tailwind, Trick Room)
3. COVERAGE: Different types between leads for coverage
4. DURABILITY: Leads need to survive turn 1
5. SETUP: Pokemon that can set Terrain/Weather/Screens
6. META: Favor meta-strong choices

Consider the opponent's likely leads based on their 6-Pokemon team.
Return 2 species names from the available list."""
                },
                {
                    "role": "user",
                    "content": json.dumps({
                        "my_roster": [{
                            "name": name,
                            "types": my_types.get(name, [])
                        } for name in my_four],
                        "opponent_roster": [{
                            "name": name,
                            "types": opp_types.get(name, [])
                        } for name in opponent_six]
                    })
                }
            ]

            schema = {
                "type": "object",
                "properties": {
                    "lead_1": {"type": "string"},
                    "lead_2": {"type": "string"},
                    "reasoning": {"type": "string"}
                },
                "required": ["lead_1", "lead_2", "reasoning"],
                "additionalProperties": False
            }

            # Use 3s timeout
            timeout = min(time_budget - 1, 3.0)
            if timeout < 1:
                return None

            result = self.provider.complete_structured(
                messages,
                "lead_selection",
                schema,
                timeout=timeout
            )

            lead_1 = result.get("lead_1", "").lower()
            lead_2 = result.get("lead_2", "").lower()

            # Validate leads are in roster
            my_roster_lower = [n.lower() for n in my_four]
            if lead_1 in my_roster_lower and lead_2 in my_roster_lower and lead_1 != lead_2:
                # Return with original casing
                leads = [
                    next(n for n in my_four if n.lower() == lead_1),
                    next(n for n in my_four if n.lower() == lead_2)
                ]
                print(f"🧠 LLM leads: {leads[0]} + {leads[1]} ({result.get('reasoning', '')})")
                return leads

            return None

        except Exception as e:
            print(f"⚠️  LLM lead selection failed (falling back to heuristics): {e}")
            return None
    
    def _choose_leads_fast(self, my_four: list[str], opponent_six: list[str]) -> list[str]:
        """
        Choose the best 2 leads by meta priority and optional LLM.
        
        Tries LLM first if available, falls back to simple heuristic.
        """
        # Try LLM with 5s budget (team preview has 15s total)
        leads = self._choose_leads_llm(my_four, opponent_six, time_budget=5.0)
        if leads:
            return leads

        # Fallback: return first 2 (team is pre-sorted by builder)
        return my_four[:2]
    
    def _choose_leads(self, my_four: list[str], opponent_six: list[str]) -> list[str]:
        """Deprecated: use _choose_leads_fast instead."""
        return self._choose_leads_fast(my_four, opponent_six)

    def _handle_battle_move(self, state: GameState, context: DecisionContext) -> Any:
        """
        Handle battle move decisions - evaluate moves and switches.

        Returns structured dict matching GAMES.md contract:
        {"type": "doubles_turn", "slot_0": {...}, "slot_1": {...}}
        where each slot is {"type": "move", "move_id": ..., "target": <int>}
        or {"type": "switch", "species": ...} or {"type": "pass"}
        
        IMPORTANT: There's only ONE legal_action (template). We BUILD the response from observation.
        """
        try:
            # Get time budget
            observation = state.raw.get("observation", {})
            time_budget = self._get_time_budget_for_battle(observation)

            # Parse field state
            my_active = observation.get("my_active", [])  # [slot 0, slot 1]
            opponent_active = observation.get("opponent_active", [])  # [pos A, pos B]

            # Note: my_active might be empty early in turn, but we can still have moves/switches
            if my_active and len(my_active) >= 2:
                print(f"🎮 Battle turn: slot0={my_active[0]}, slot1={my_active[1]} vs opp={opponent_active}")
            else:
                print(f"⚠️  my_active incomplete: {my_active}, but will check for available moves/switches")

            # Extract available moves/switches from observation, not legal_actions
            # legal_actions has only ONE entry (the template)
            my_moves = observation.get("my_moves", [])  # Moves for active Pokemon
            my_switches = observation.get("my_switches", [])  # Available switches
            
            # Build action options for each slot
            slot0_options = []
            slot1_options = []

            # Add move options (SKIP EMPTY MOVES - they're just default placeholders)
            for i, move_data in enumerate(my_moves[:4]):  # Typically 4 moves max
                # CRITICAL: Skip empty move dicts - they indicate missing data
                if not move_data or not move_data.get("id"):
                    continue
                
                move_id = move_data.get("id")
                move_name = move_data.get("name", move_id)
                slot0_options.append({
                    "type": "move",
                    "action": {"type": "move", "move_id": move_id, "target": 1},
                    "label": f"Move: {move_name}",
                    "data": move_data
                })

            # Add switch options
            for switch_data in my_switches:
                species = switch_data.get("species", switch_data.get("name", "unknown"))
                slot0_options.append({
                    "type": "switch",
                    "action": {"type": "switch", "species": species},
                    "label": f"Switch to: {species}",
                    "data": switch_data
                })

            # Slot1 (second Pokemon) - usually can only pass or use specific moves
            my_moves_slot1 = observation.get("my_moves_slot1", [{}]) if "my_moves_slot1" in observation else my_moves
            for i, move_data in enumerate(my_moves_slot1[:4]):
                # CRITICAL: Skip empty move dicts
                if not move_data or not move_data.get("id"):
                    continue
                
                move_id = move_data.get("id")
                move_name = move_data.get("name", move_id)
                slot1_options.append({
                    "type": "move",
                    "action": {"type": "move", "move_id": move_id, "target": 2},
                    "label": f"Move: {move_name}",
                    "data": move_data
                })

            # Always allow pass for slot1 (support Pokemon)
            slot1_options.append({
                "type": "pass",
                "action": {"type": "pass"},
                "label": "Pass",
                "data": {}
            })
            
            # If slot1 has no moves from observation, try to extract from template
            if not slot1_options or (len(slot1_options) == 1 and slot1_options[0].get("type") == "pass"):
                print(f"ℹ️  slot1 has no moves from observation, trying template...")
                if state.legal_actions:
                    try:
                        template = state.legal_actions[0].input.get("action", {})
                        slots = template.get("slots", [])
                        if slots and len(slots) > 1:
                            slot1_template = slots[1]
                            options = slot1_template.get("options", [])
                            for opt in options:
                                if opt.get("type") == "move":
                                    # Transform to proper action format
                                    target_options = opt.get("target_options", [])
                                    if target_options:
                                        best_target = target_options[0]["target"]
                                        slot1_options.insert(0, {  # Insert before pass
                                            "type": "move",
                                            "action": {
                                                "type": "move",
                                                "move_id": opt.get("move_id"),
                                                "target": best_target
                                            },
                                            "label": f"Move: {opt.get('move_id')}",
                                            "data": opt
                                        })
                                        print(f"   ✅ Added move {opt.get('move_id')} from template")
                    except Exception as e:
                        print(f"   Failed to extract slot1 from template: {e}")

            print(f"ℹ️  slot0 has {len(slot0_options)} options, slot1 has {len(slot1_options)} options")
            
            # Safety check: slot0 MUST have options (can't pass in slot 0 during normal battle)
            if not slot0_options:
                print(f"🚨 CRITICAL: slot0 has no valid options!")
                print(f"   my_moves: {my_moves}")
                print(f"   my_switches: {my_switches}")
                print(f"   Trying to extract from legal_actions template...")
                
                # Try to extract valid moves from legal_actions template
                if state.legal_actions:
                    try:
                        template = state.legal_actions[0].input.get("action", {})
                        slots = template.get("slots", [])
                        if slots and len(slots) > 0:
                            slot0_template = slots[0]
                            options = slot0_template.get("options", [])
                            if options:
                                # Transform template move into proper action format
                                template_action = options[0]
                                if template_action.get("type") == "move":
                                    # Template has the move, need to pick a valid target
                                    target_options = template_action.get("target_options", [])
                                    if target_options:
                                        best_target = target_options[0]["target"]
                                        best_slot0 = {
                                            "type": "move",
                                            "move_id": template_action.get("move_id"),
                                            "target": best_target
                                        }
                                        print(f"   ✅ Extracted move {template_action.get('move_id')} with target {best_target}")
                                    else:
                                        best_slot0 = template_action  # Return as-is
                                else:
                                    best_slot0 = template_action
                                print(f"   ✅ Using first option from template: {best_slot0}")
                            else:
                                best_slot0 = {"type": "pass"}
                        else:
                            best_slot0 = {"type": "pass"}
                    except Exception as e:
                        print(f"   Failed to extract from template: {e}")
                        import traceback
                        traceback.print_exc()
                        best_slot0 = {"type": "pass"}
                else:
                    best_slot0 = {"type": "pass"}
            else:
                # Pick best action for each slot using LLM or heuristics
                active_name = my_active[0] if my_active else "unknown"
                best_slot0 = self._pick_best_action_from_options(
                    slot0_options, active_name, opponent_active, observation, time_budget, slot_num=0
                )
            
            # Safety check: slot1 should always have pass option (which we add explicitly)
            # But if we have valid moves, don't use pass
            if not slot1_options or (len(slot1_options) == 1 and slot1_options[0].get("type") == "pass"):
                # Only pass available
                print(f"ℹ️  slot1: only pass available")
                best_slot1 = {"type": "pass"}
            else:
                # We have real moves/switches for slot1
                active_name = my_active[1] if len(my_active) > 1 else "unknown"
                best_slot1 = self._pick_best_action_from_options(
                    slot1_options, active_name, opponent_active, observation, time_budget, slot_num=1
                )
                # If LLM returns None or pass when we have moves, pick first move instead
                if not best_slot1 or best_slot1.get("type") == "pass":
                    for opt in slot1_options:
                        if opt.get("type") != "pass":
                            best_slot1 = opt.get("action", opt)
                            print(f"ℹ️  slot1: LLM chose pass but moves available, using first move instead")
                            break

            # Build doubles_turn response - return dict directly (not wrapped)
            response = {
                "type": "doubles_turn",
                "slot_0": best_slot0 if best_slot0 else {"type": "pass"},
                "slot_1": best_slot1 if best_slot1 else {"type": "pass"}
            }

            print(f"ℹ️  Response: {response}")
            return response

        except Exception as e:
            print(f"⚠️  Battle move selection failed: {e}")
            import traceback
            traceback.print_exc()
            # Fallback: return safe default
            return {
                "type": "doubles_turn",
                "slot_0": {"type": "pass"},
                "slot_1": {"type": "pass"}
            }

    def _pick_best_action_from_options(
        self, options: list[dict], my_active: str, opponent_active: list,
        observation: dict, time_budget: float, slot_num: int
    ) -> dict | None:
        """Pick best action from a list of options (move/switch/pass dicts).
        
        Uses multi-stage ranking:
        1. LLM decision (if available)
        2. Phase B simulation (if enough time)
        3. Heuristic scoring fallback
        
        Returns the actual action dict {"type": "move"/"switch"/"pass", ...}
        """
        if not options:
            print(f"⚠️  No options for slot {slot_num}")
            return None

        # Try LLM if available (fastest)
        if observation and self.provider:
            llm_choice = self._get_llm_battle_move_from_options(
                options, my_active, opponent_active, observation, time_budget, slot_num
            )
            if llm_choice:
                return llm_choice

        # Phase B: Try simulation-based ranking if enough time
        if time_budget >= 10 and observation:
            sim_choice = self._rank_actions_by_simulation(
                options, my_active, opponent_active, observation, time_budget, slot_num
            )
            if sim_choice:
                return sim_choice

        # Fallback: heuristic scoring
        best_score = -999
        best_option = options[0]

        for option in options:
            score = self._score_option(option, my_active, opponent_active, observation)
            if score > best_score:
                best_score = score
                best_option = option

        return best_option.get("action") if best_option else None

    def _score_option(self, option: dict, my_active: str, opponent_active: list, observation: dict) -> float:
        """Score a move/switch/pass option using Pokemon VGC knowledge."""
        option_type = option.get("type", "pass")
        score = 0.0

        if option_type == "move":
            move_data = option.get("data", {})
            move_id = move_data.get("move_id", "").lower()
            move_name = move_data.get("name", move_id).lower()
            power = move_data.get("base_power", 0)
            accuracy = move_data.get("accuracy", 1.0)
            
            # === KNOWLEDGE-BASED PRIORITY ===
            # Check if this move is known to be good in Doubles
            knowledge_priority = should_prioritize_move(move_name)
            score += knowledge_priority * 2  # Up to 20 points from knowledge
            
            # === MOVE STRATEGY TYPE BONUS ===
            strategy_type = get_move_strategy_type(move_name)
            strategy_bonus = {
                "spread": 8,      # Heat Wave, Discharge - hit all
                "redirect": 10,   # Follow Me, Rage Powder - protect ally
                "priority": 7,    # Extreme Speed, Quick Attack
                "setup": 6,       # Trick Room, Tailwind
                "status": 5,      # Spore, Toxic
                "protect": 9,     # Protect, Wide Guard
                "control": 4,     # Trick, etc
                "attack": 3,      # Normal damaging moves
            }
            score += strategy_bonus.get(strategy_type, 3)
            
            # === POWER SCORING ===
            # Normalize power score (max 100 power moves)
            power_score = min(power / 100.0 * 8, 8)
            score += power_score
            
            # === TYPE ADVANTAGE (from TYPE_CHART) ===
            if opponent_active:
                opp_name = opponent_active[0] if isinstance(opponent_active, list) else opponent_active
                try:
                    matchup = evaluate_move_matchup(move_name, opp_name)
                    score += matchup * 10  # Type advantage is valuable
                except:
                    pass
            
            # === PRIORITY MOVES (Priority > 0 = goes first) ===
            priority = move_data.get("priority", 0)
            if priority > 0:
                score += priority * 4  # Priority is valuable (max +8)
            elif priority < 0:
                score -= 2  # Negative priority is risky
            
            # === SPREAD DAMAGE MULTIPLIER (Doubles specific) ===
            # Moves that hit both opponents are worth more
            if any(kw in move_name for kw in ["heat-wave", "discharge", "dazzling-gleam", "explosion", "rock-slide"]):
                score *= 1.2  # 20% bonus for spread damage
            
            # === COVERAGE BONUS ===
            # Different type than current Pokemon = good coverage
            try:
                my_types = self._get_pokemon_types(my_active)
                move_type = move_data.get("move_type", "").lower()
                if move_type and move_type not in [t.lower() for t in my_types]:
                    score += 2  # Coverage move bonus
            except:
                pass
            
            # === ACCURACY PENALTY ===
            if accuracy < 1.0:
                score *= accuracy  # Multiply by accuracy to penalize risky moves
            
            # === BONUS: IS THIS POKEMON'S KEY MOVE? ===
            try:
                key_moves = get_best_moves(my_active)
                if move_name in [m.lower().replace("_", "-") for m in key_moves]:
                    score += 3  # Bonus for using Pokemon's signature move
            except:
                pass

        elif option_type == "switch":
            switch_data = option.get("data", {})
            species = switch_data.get("species", "").lower()
            hp_percent = switch_data.get("hp_percent", 1.0)
            
            # === POKEMON TIER BONUS ===
            # Prefer meta-relevant Pokemon
            if is_meta_pokemon(species):
                score += 5
            
            tier = get_pokemon_tier(species)
            tier_bonus = {"S": 5, "A": 4, "B": 2, "C": 0}
            score += tier_bonus.get(tier, 0)
            
            # === HP PRIORITY ===
            score += hp_percent * 8  # Prefer full health switches
            
            # === TYPE ADVANTAGE ===
            if opponent_active:
                opp_name = opponent_active[0] if isinstance(opponent_active, list) else opponent_active
                try:
                    new_types = set(self._get_pokemon_types(species))
                    opp_types = set(self._get_pokemon_types(opp_name))
                    
                    if opp_types:
                        opp_type = list(opp_types)[0]
                        opp_chart = TYPE_CHART.get(opp_type, {})
                        weak_to = opp_chart.get("weak_to", [])
                        
                        # Bonus for resisting opponent type
                        if any(t in weak_to for t in new_types):
                            score += 10
                except:
                    pass
            
            # === RISKY SWITCHES ===
            if hp_percent < 0.3:
                score -= 5  # Switching in low-HP Pokemon is risky

        elif option_type == "pass":
            score = 0  # Lowest priority (but not negative)

        return score

    def _get_llm_battle_move_from_options(
        self, options: list[dict], my_active: str, opponent_active: list,
        observation: dict, time_budget: float, slot_num: int
    ) -> dict | None:
        """Use LLM to pick best action from options.
        
        Returns the action dict, or None if LLM unavailable/timeout.
        """
        if not self.provider or time_budget < 2:
            return None

        try:
            # Build option descriptions
            option_info = []
            for i, opt in enumerate(options):
                opt_type = opt.get("type", "pass")
                label = opt.get("label", f"Option {i}")
                data = opt.get("data", {})
                option_info.append({
                    "index": i,
                    "type": opt_type,
                    "label": label,
                    "details": str(data)[:200]  # Truncate data
                })

            # Get field state
            weather = observation.get("weather", "none")
            terrain = observation.get("terrain", "none")

            messages = [
                {
                    "role": "system",
                    "content": f"""You are a Pokemon VGC Doubles battle strategist choosing an action for slot {slot_num}.

PRIORITY (in order):
1. PROTECTION: Protect/Follow Me when needed
2. TYPE ADVANTAGE: Move with STAB + super-effective
3. COVERAGE: Hit opponent's weakness  
4. SETUP: Beneficial stat change/speed control
5. UTILITY: Healing/support/status
6. DAMAGE: Raw damage output

Consider: weather={weather}, terrain={terrain}, and double battle positioning.

Return the INDEX of the BEST option from available choices."""
                },
                {
                    "role": "user",
                    "content": json.dumps({
                        "my_active": my_active,
                        "opponent_active": opponent_active,
                        "weather": weather,
                        "terrain": terrain,
                        "slot": slot_num,
                        "available_options": option_info
                    })
                }
            ]

            schema = {
                "type": "object",
                "properties": {
                    "best_index": {"type": "integer"},
                    "reasoning": {"type": "string"}
                },
                "required": ["best_index", "reasoning"],
                "additionalProperties": False
            }

            # Use 1.5s timeout (leave buffer)
            timeout = min(time_budget - 0.5, 1.5)
            if timeout < 0.5:
                return None

            result = self.provider.complete_structured(
                messages,
                "battle_action_decision",
                schema,
                timeout=timeout
            )

            best_idx = result.get("best_index", 0)
            if 0 <= best_idx < len(options):
                chosen = options[best_idx]
                print(f"🧠 LLM slot{slot_num}: chose {chosen.get('label')} ({result.get('reasoning', '')})")
                return chosen.get("action")

            return None

        except Exception as e:
            print(f"⚠️  LLM battle action failed (falling back to heuristics): {e}")
            return None

    def _rank_actions_by_simulation(
        self, options: list[dict], my_active: str, opponent_active: list,
        observation: dict, time_budget: float, slot_num: int
    ) -> dict | None:
        """Phase B: Rank actions by simulated turn outcomes.
        
        Simulates each action against likely opponent actions and scores the results.
        Returns the best action dict, or None if simulation fails.
        """
        try:
            # Build current battle state from observation
            state = self._build_battle_state(observation)
            if not state:
                return None

            start_time = time.time()
            best_score = -999999
            best_action = None

            # Simulate each option
            for i, option in enumerate(options):
                if time.time() - start_time > time_budget * 0.8:  # Leave 20% buffer
                    break

                action_dict = option.get("action", {})
                
                # Predict likely opponent actions
                opp_moves = observation.get("opponent_active_moves", [])
                opp_switches = observation.get("opponent_switches", [])
                opp_actions = self.simulator.predict_opponent_actions(state, opp_moves, opp_switches)

                # Simulate against each opponent scenario
                total_score = 0.0
                for opp_action in opp_actions[:3]:  # Limit to top 3 likely actions
                    new_state = self.simulator.simulate_turn(
                        state,
                        my_actions={"slot_0": action_dict, "slot_1": {"type": "pass"}},
                        opp_actions={"slot_0": opp_action, "slot_1": {"type": "pass"}}
                    )
                    
                    outcome_score = self.simulator._score_state(state, new_state)
                    total_score += outcome_score

                avg_score = total_score / max(len(opp_actions[:3]), 1)
                
                if avg_score > best_score:
                    best_score = avg_score
                    best_action = action_dict

                print(f"  🔮 Sim slot{slot_num} opt{i}: {option.get('label')} → score {avg_score:.1f}")

            if best_action:
                elapsed = time.time() - start_time
                print(f"✨ Phase B simulation chose best action in {elapsed:.2f}s (slot {slot_num})")
                return best_action

            return None

        except Exception as e:
            print(f"⚠️  Simulation failed (falling back): {e}")
            return None

    def _build_battle_state(self, observation: dict) -> BattleState | None:
        """Build a BattleState from observation data for simulation.
        
        Extracts Pokemon info from observation and constructs state objects.
        """
        try:
            my_active = observation.get("my_active", [])
            opp_active = observation.get("opponent_active", [])
            
            if not my_active or not opp_active:
                return None

            # Extract Pokemon info (name, HP, types)
            my_slot0_name = my_active[0] if isinstance(my_active, list) and len(my_active) > 0 else "unknown"
            my_slot1_name = my_active[1] if isinstance(my_active, list) and len(my_active) > 1 else "unknown"
            opp_slot0_name = opp_active[0] if isinstance(opp_active, list) and len(opp_active) > 0 else "unknown"
            opp_slot1_name = opp_active[1] if isinstance(opp_active, list) and len(opp_active) > 1 else "unknown"

            # Get HP values (observation may have hp_field or health percentages)
            my_slot0_hp = observation.get("my_hp", [100, 100])[0]
            my_slot1_hp = observation.get("my_hp", [100, 100])[1] if len(observation.get("my_hp", [100, 100])) > 1 else 100
            opp_slot0_hp = observation.get("opponent_hp", [100, 100])[0]
            opp_slot1_hp = observation.get("opponent_hp", [100, 100])[1] if len(observation.get("opponent_hp", [100, 100])) > 1 else 100

            # Get types
            my_slot0_types = self._get_pokemon_types(my_slot0_name)
            my_slot1_types = self._get_pokemon_types(my_slot1_name)
            opp_slot0_types = self._get_pokemon_types(opp_slot0_name)
            opp_slot1_types = self._get_pokemon_types(opp_slot1_name)

            state = BattleState(
                my_slot0=PokemonState(my_slot0_name, my_slot0_hp, 100, my_slot0_types),
                my_slot1=PokemonState(my_slot1_name, my_slot1_hp, 100, my_slot1_types),
                opp_slot0=PokemonState(opp_slot0_name, opp_slot0_hp, 100, opp_slot0_types),
                opp_slot1=PokemonState(opp_slot1_name, opp_slot1_hp, 100, opp_slot1_types),
                weather=observation.get("weather", "none"),
                terrain=observation.get("terrain", "none"),
                turn=observation.get("turn", 0)
            )
            
            return state

        except Exception as e:
            print(f"⚠️  Failed to build battle state: {e}")
            return None


def create_agent() -> PokemonLLMAgent:
    """Factory function for the agent."""
    return PokemonLLMAgent()
