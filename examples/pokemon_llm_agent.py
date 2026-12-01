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
    """LLM-based Pokemon agent with specialized strategy knowledge."""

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
                    if isinstance(template, dict) and "bring" in template:
                        bring = template.get("bring", [])[:4]
                        leads = bring[:2]
                        return {
                            "type": "select_lineup",
                            "bring": bring,
                            "leads": leads
                        }
        except Exception as e:
            print(f"⚠️  Team preview fallback extraction failed: {e}")
        
        # Absolute last resort: just return first action template if nothing else works
        # This should never happen but prevents complete failure
        return {
            "type": "select_lineup",
            "bring": ["pokemon1", "pokemon2", "pokemon3", "pokemon4"],
            "leads": ["pokemon1", "pokemon2"]
        }
    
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
        """
        try:
            # Get time budget
            observation = state.raw.get("observation", {})
            time_budget = self._get_time_budget_for_battle(observation)

            # Parse field state
            my_active = observation.get("my_active", [])  # [slot 0, slot 1]
            opponent_active = observation.get("opponent_active", [])  # [pos A, pos B]

            if not my_active or len(my_active) < 2:
                # Return fallback dict instead of Action object
                print(f"⚠️  Cannot parse active Pokemon: my_active={my_active}")
                return {
                    "type": "doubles_turn",
                    "slot_0": {"type": "pass"},
                    "slot_1": {"type": "pass"}
                }

            print(f"🎮 Battle turn: {my_active[0]} vs {opponent_active}, {len(state.legal_actions)} legal actions")

            # Group legal actions by slot
            slot0_actions = []
            slot1_actions = []

            for action in state.legal_actions:
                action_id = getattr(action, 'action_id', '')
                # Slot format varies by platform; check if action has slot info
                if hasattr(action, 'input') and isinstance(action.input, dict):
                    slot = action.input.get("slot", 0)
                    if slot == 0:
                        slot0_actions.append(action)
                    elif slot == 1:
                        slot1_actions.append(action)
                else:
                    # If no slot info, assume we need to pick for both
                    slot0_actions.append(action)

            # Ensure we have actions for both slots
            if not slot0_actions:
                slot0_actions = state.legal_actions
                print(f"ℹ️  No explicit slot 0 actions, using all legal actions")
            if not slot1_actions:
                slot1_actions = state.legal_actions
                print(f"ℹ️  No explicit slot 1 actions, using all legal actions")

            print(f"ℹ️  slot0_actions={len(slot0_actions)}, slot1_actions={len(slot1_actions)}")

            # Score and pick for each slot (with LLM if available)
            best_slot0 = self._pick_best_action(slot0_actions, my_active[0], opponent_active, observation, time_budget)
            best_slot1 = self._pick_best_action(slot1_actions, my_active[1], opponent_active, observation, time_budget)

            print(f"ℹ️  Selected: slot0={getattr(best_slot0, 'action_id', None)}, slot1={getattr(best_slot1, 'action_id', None)}")

            # Build doubles_turn response - return dict directly (not wrapped)
            response = {
                "type": "doubles_turn",
                "slot_0": self._action_to_dict(best_slot0),
                "slot_1": self._action_to_dict(best_slot1)
            }

            print(f"ℹ️  Response: {response}")
            return response

        except Exception as e:
            print(f"⚠️  Battle move selection failed: {e}")
            import traceback
            traceback.print_exc()
            # Fallback: pick first legal action for each slot
            if state.legal_actions:
                return {
                    "type": "doubles_turn",
                    "slot_0": self._action_to_dict(state.legal_actions[0]),
                    "slot_1": self._action_to_dict(state.legal_actions[0] if len(state.legal_actions) == 1 else state.legal_actions[1] if len(state.legal_actions) > 1 else None)
                }
            return {
                "type": "doubles_turn",
                "slot_0": {"type": "pass"},
                "slot_1": {"type": "pass"}
            }

    def _pick_best_action(
        self, actions: list, my_active: str, opponent_active: list, observation: dict | None = None, time_budget: float = 10.0
    ) -> Any:
        """Pick the best action from a list for a single slot.
        
        First tries LLM if available and time permits, falls back to heuristic scoring.
        ALWAYS returns an action if one is available (never None).
        """
        if not actions:
            print(f"⚠️  No actions available for {my_active}")
            return None

        # Try LLM first
        if observation and self.provider:
            llm_action_id = self._get_llm_battle_move(actions, my_active, opponent_active, observation, time_budget)
            if llm_action_id:
                for action in actions:
                    if getattr(action, 'action_id', '') == llm_action_id:
                        return action

        # Fallback to heuristic scoring
        best_score = -999
        best_action = actions[0]  # Always default to first action if heuristic fails

        for action in actions:
            score = self._score_battle_action(action, my_active, opponent_active)
            if score > best_score:
                best_score = score
                best_action = action

        if not best_action:
            print(f"⚠️  Scoring failed, returning first action for {my_active}")
            best_action = actions[0]
        
        return best_action  # Always return something (never None if actions non-empty)

    def _action_to_dict(self, action: Any) -> dict:
        """Convert a LegalAction to a doubles turn dict for one slot."""
        if not action:
            return {"type": "pass"}

        try:
            action_id = getattr(action, 'action_id', '')
            action_label = getattr(action, 'label', '')

            print(f"ℹ️  Parsing action: id={action_id!r}, label={action_label!r}")

            # Move: "move:<move_id>" or similar
            if 'move' in action_id.lower() or action_id.startswith('move:'):
                move_id = action_id.split(':')[-1] if ':' in action_id else action_id
                # Try to extract target from action input
                target = 1  # Default to opponent slot 0
                if hasattr(action, 'input') and isinstance(action.input, dict):
                    target = action.input.get("target", 1)
                result = {
                    "type": "move",
                    "move_id": move_id,
                    "target": target
                }
                print(f"✅ Move: {result}")
                return result

            # Switch: "switch:<species>" or similar
            elif 'switch' in action_id.lower() or action_id.startswith('switch:'):
                species = action_id.split(':')[-1] if ':' in action_id else action_id
                result = {
                    "type": "switch",
                    "species": species
                }
                print(f"✅ Switch: {result}")
                return result

            # Pass/stay (implicit in action structure)
            else:
                print(f"⚠️  Unknown action format, defaulting to pass")
                return {"type": "pass"}

        except Exception as e:
            print(f"❌ Error parsing action {action}: {e}")
            return {"type": "pass"}

    def _get_llm_battle_move(
        self, actions: list, my_active: str, opponent_active: list, observation: dict, time_budget: float
    ) -> str | None:
        """
        Use LLM to select best battle move considering strategy.

        Returns action_id of best move, or None if LLM unavailable/timeout.
        Falls back to heuristic scoring if LLM fails.
        """
        if not self.provider or time_budget < 3:
            return None

        try:
            # Build action descriptions
            action_info = []
            for action in actions:
                action_id = getattr(action, 'action_id', '')
                label = getattr(action, 'label', '')
                action_info.append({"action_id": action_id, "label": label})

            # Get field state
            weather = observation.get("weather", "none")
            terrain = observation.get("terrain", "none")
            my_stats = observation.get("my_stats", [{}])[0] if observation.get("my_stats") else {}
            opp_stats = observation.get("opponent_stats", [{}])[0] if observation.get("opponent_stats") else {}

            messages = [
                {
                    "role": "system",
                    "content": """You are a Pokemon VGC Doubles battle strategist.
Your job is to select the best move for the current turn.

PRIORITY (in order):
1. PROTECTION: Prevent KO (Protect/Follow Me/Ally Switch)
2. TYPE ADVANTAGE: Move with STAB + super-effective damage
3. COVERAGE: Hit opponent's weakness with coverage move
4. SETUP: Beneficial stat change/speed control (Swordsdance, Trick Room, Tailwind)
5. UTILITY: Healing/support/status moves
6. DAMAGE: Raw damage output move

Consider: weather, terrain, stat stages, and double battle positioning.

Return the action_id of the BEST move."""
                },
                {
                    "role": "user",
                    "content": json.dumps({
                        "my_active": my_active,
                        "my_stats": my_stats,
                        "opponent_active": opponent_active,
                        "opponent_stats": opp_stats,
                        "weather": weather,
                        "terrain": terrain,
                        "available_actions": action_info
                    })
                }
            ]

            schema = {
                "type": "object",
                "properties": {
                    "best_action_id": {"type": "string"},
                    "reasoning": {"type": "string"}
                },
                "required": ["best_action_id", "reasoning"],
                "additionalProperties": False
            }

            # Use 2s timeout (leave buffer)
            timeout = min(time_budget - 1, 2.0)
            if timeout < 1:
                return None

            result = self.provider.complete_structured(
                messages,
                "battle_move_decision",
                schema,
                timeout=timeout
            )

            action_id = result.get("best_action_id")
            # Validate it's in our action list
            if action_id and any(a.get("action_id") == action_id for a in action_info):
                print(f"🧠 LLM move: {action_id} ({result.get('reasoning', '')})")
                return action_id

            return None

        except Exception as e:
            print(f"⚠️  LLM battle move failed (falling back to heuristics): {e}")
            return None

    def _score_battle_action(self, action: Any, my_active: str, opponent_active: list) -> float:
        """
        Score a battle action (move or switch) using type matchups.

        Uses pokemon_battle_optimizer functions for robust evaluation.
        """
        try:
            action_id = getattr(action, 'action_id', '')
            action_label = getattr(action, 'label', '').lower()

            score = 0.0

            # Prioritize high-priority moves (Protect, Trick Room, etc.)
            if any(keyword in action_label for keyword in HIGH_PRIORITY_MOVES):
                score += 15

            # Evaluate move effectiveness vs opponent
            if 'move' in action_id.lower() and opponent_active:
                opponent_name = opponent_active[0] if isinstance(opponent_active, list) else opponent_active
                matchup_score = evaluate_move_matchup(action_label, opponent_name)
                score += matchup_score * 10

            # Evaluate switch-in
            elif 'switch' in action_id.lower():
                new_species = action_id.split(':')[-1] if ':' in action_id else ''
                if new_species and opponent_active:
                    opp_name = opponent_active[0] if isinstance(opponent_active, list) else opponent_active
                    # Positive score if switch-in has type advantage
                    new_types = set(self._get_pokemon_types(new_species))
                    opp_types = set(self._get_pokemon_types(opp_name))
                    if opp_types:
                        opp_type = list(opp_types)[0]
                        opp_chart = TYPE_CHART.get(opp_type, {})
                        if any(t in opp_chart.get("weak_to", []) for t in new_types):
                            score += 8
                score += 5  # Base switch score

            else:
                # Pass or other action
                score += 1

            return score

        except Exception as e:
            print(f"⚠️  Failed to score action: {e}")
            return 0.0


def create_agent() -> PokemonLLMAgent:
    """Factory function for the agent."""
    return PokemonLLMAgent()
