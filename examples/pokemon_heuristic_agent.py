"""Pokemon VGC heuristic baseline agent (no LLM).

This agent uses only heuristic decision-making to establish a baseline for
comparison with the LLM agent. It demonstrates that reasonable play is possible
without expensive LLM calls.

Usage:
    python -m agent --tournament --agent examples.pokemon_heuristic_agent
    python -m agent --tournament --match --agent examples.pokemon_heuristic_agent

Decision strategy:
1. Team Preview: Pick top 4 Pokemon by VGC meta priority
2. Battle moves: Score by type coverage, move power, and status effect value
3. Switches: Consider type advantages and remaining health
4. No LLM calls - all logic is pure heuristics

This is a good baseline to measure LLM improvement against.
"""

import random
from agent.game_state import GameState, DecisionContext, LegalAction
from examples.pokemon_battle_optimizer import (
    PokemonBattleOptimizer,
    TYPE_EFFECTIVENESS,
    VGC_META_PRIORITY
)


class PokemonHeuristicAgent:
    """Simple heuristic-based Pokemon VGC Doubles agent."""

    def __init__(self):
        self.optimizer = PokemonBattleOptimizer()
        self.my_team_names = []  # Track drafted team

    def choose_action(self, state: GameState, context: DecisionContext):
        """Route to appropriate decision method."""
        raw = state.raw
        game_type = raw.get("game_type", "")

        if game_type == "pokemon_draft":
            return self._handle_draft(state)
        elif game_type == "pokemon_vgc_doubles_draft":
            match_phase = raw.get("match_phase", "")
            if match_phase == "team_preview":
                return self._handle_team_preview(state)
            else:
                return self._handle_battle_move(state)
        else:
            # Fallback for other game types
            if state.legal_actions:
                return state.legal_actions[0]
            return None

    def _handle_draft(self, state: GameState) -> dict:
        """Pick Pokemon during draft phase."""
        try:
            observation = state.raw.get("observation", {})
            available = observation.get("available_pokemon", [])

            if not available:
                print("⚠️  No available Pokemon for draft")
                if state.legal_actions:
                    return state.legal_actions[0]
                return None

            # Pick highest meta-priority Pokemon available
            best_pick = max(available, key=lambda p: VGC_META_PRIORITY.get(p.lower(), 0))
            self.my_team_names.append(best_pick)

            print(f"🎯 Drafted: {best_pick}")
            return {"type": "pick", "species": best_pick}

        except Exception as e:
            print(f"⚠️  Draft failed: {e}")
            if state.legal_actions:
                return state.legal_actions[0]
            return None

    def _handle_team_preview(self, state: GameState) -> dict:
        """Select 4 Pokemon and 2 leads from drafted team."""
        try:
            if state.legal_actions:
                first_action = state.legal_actions[0]
                if hasattr(first_action, 'input'):
                    template = first_action.input.get("action", {})
                    roster = template.get("roster", [])

                    if roster and len(roster) >= 4:
                        # Sort by meta priority and pick top 4
                        sorted_roster = sorted(roster, key=lambda p: VGC_META_PRIORITY.get(p.lower(), 0), reverse=True)
                        best_4 = sorted_roster[:4]
                        best_leads = best_4[:2]

                        print(f"🎲 Team: {best_4}, leads: {best_leads}")
                        return {
                            "type": "select_lineup",
                            "bring": best_4,
                            "leads": best_leads
                        }

            # Fallback
            print("⚠️  Team preview fallback")
            return None

        except Exception as e:
            print(f"⚠️  Team preview failed: {e}")
            return None

    def _handle_battle_move(self, state: GameState) -> dict:
        """Pick best move/switch for each slot based on heuristics."""
        try:
            observation = state.raw.get("observation", {})
            my_active = observation.get("my_active", [])
            opponent_active = observation.get("opponent_active", [])

            if not my_active or len(my_active) < 2:
                print(f"⚠️  Incomplete field state: my_active={my_active}")
                return {
                    "type": "doubles_turn",
                    "slot_0": {"type": "pass"},
                    "slot_1": {"type": "pass"}
                }

            # Get available actions
            my_moves = observation.get("my_moves", [])
            my_switches = observation.get("my_switches", [])
            my_moves_slot1 = observation.get("my_moves_slot1", my_moves)

            # Build options for each slot
            slot0_options = self._build_slot_options(my_moves, my_switches, slot_num=0)
            slot1_options = self._build_slot_options(my_moves_slot1, [], slot_num=1)

            # Pick best action using heuristics only
            if not slot0_options:
                slot0_options = self._extract_template_options(state, slot_num=0)

            if not slot1_options:
                slot1_options = self._extract_template_options(state, slot_num=1)

            # Score and pick
            best_slot0 = self._score_and_pick(slot0_options, my_active[0], opponent_active)
            best_slot1 = self._score_and_pick(slot1_options, my_active[1], opponent_active)

            response = {
                "type": "doubles_turn",
                "slot_0": best_slot0 or {"type": "pass"},
                "slot_1": best_slot1 or {"type": "pass"}
            }

            print(f"🎯 Move: slot0={best_slot0.get('type')}, slot1={best_slot1.get('type')}")
            return response

        except Exception as e:
            print(f"⚠️  Battle move failed: {e}")
            return {
                "type": "doubles_turn",
                "slot_0": {"type": "pass"},
                "slot_1": {"type": "pass"}
            }

    def _build_slot_options(self, moves: list, switches: list, slot_num: int) -> list:
        """Build action options from moves and switches."""
        options = []

        # Add moves
        for move_data in moves:
            if not move_data or not move_data.get("id"):
                continue

            move_id = move_data.get("id")
            power = move_data.get("base_power", 0)
            move_type = move_data.get("move_type", "").upper()

            options.append({
                "type": "move",
                "move_id": move_id,
                "move_type": move_type,
                "power": power,
                "accuracy": move_data.get("accuracy", 1.0),
                "category": move_data.get("category", "").upper(),
                "data": move_data
            })

        # Add switches
        for switch_data in switches:
            species = switch_data.get("species", "unknown")
            hp_percent = switch_data.get("hp_percent", 1.0)

            options.append({
                "type": "switch",
                "species": species,
                "hp_percent": hp_percent,
                "data": switch_data
            })

        return options

    def _extract_template_options(self, state: GameState, slot_num: int) -> list:
        """Extract options from legal_actions template."""
        try:
            if not state.legal_actions:
                return []

            template = state.legal_actions[0].input.get("action", {})
            slots = template.get("slots", [])

            if slot_num < len(slots):
                slot_template = slots[slot_num]
                options = slot_template.get("options", [])

                result = []
                for opt in options:
                    if opt.get("type") == "move":
                        # Extract move with valid target
                        target_options = opt.get("target_options", [])
                        if target_options:
                            best_target = target_options[0]["target"]
                            result.append({
                                "type": "move",
                                "move_id": opt.get("move_id"),
                                "move_type": opt.get("move_type", "").upper(),
                                "power": opt.get("base_power", 0),
                                "target": best_target,
                                "data": opt
                            })
                    elif opt.get("type") == "switch":
                        result.append({
                            "type": "switch",
                            "species": opt.get("species", "unknown"),
                            "data": opt
                        })

                return result
        except Exception as e:
            print(f"⚠️  Template extraction failed: {e}")

        return []

    def _score_and_pick(self, options: list, my_active: str, opponent_active: list) -> dict:
        """Score options and pick best one."""
        if not options:
            return {"type": "pass"}

        scored = []
        for opt in options:
            score = self._score_option(opt, my_active, opponent_active)
            scored.append((score, opt))

        # Pick highest score
        best_score, best_opt = max(scored, key=lambda x: x[0])
        result = self._option_to_action(best_opt)

        return result or {"type": "pass"}

    def _score_option(self, option: dict, my_active: str, opponent_active: list) -> float:
        """Simple heuristic scoring."""
        if option.get("type") == "move":
            score = 0

            # Base score: power
            power = option.get("power", 0)
            score += power / 150.0 * 10  # Normalize to ~10 for 150 power moves

            # Type advantage
            move_type = option.get("move_type", "").upper()
            if opponent_active and move_type:
                for opp in opponent_active:
                    if opp:
                        type_adv = TYPE_EFFECTIVENESS.get((move_type, opp), {}).get("damage", 1.0)
                        score += (type_adv - 1) * 5  # Bonus for super effective

            # Accuracy
            accuracy = option.get("accuracy", 1.0)
            if accuracy < 1.0:
                score *= accuracy

            return score

        elif option.get("type") == "switch":
            # Switch score: prefer switching to Pokemon with type advantage
            species = option.get("species", "")
            hp = option.get("hp_percent", 1.0)

            # Prefer full health switches
            score = hp * 5

            # Slight bonus based on meta priority
            meta_priority = VGC_META_PRIORITY.get(species.lower(), 0)
            score += meta_priority / 100.0

            return score

        elif option.get("type") == "pass":
            return 0

        return 0

    def _option_to_action(self, option: dict) -> dict:
        """Convert scored option to action dict."""
        if option.get("type") == "move":
            data = option.get("data", {})
            target_options = data.get("target_options", [])

            if target_options:
                target = target_options[0]["target"]
            else:
                target = option.get("target", 1)

            return {
                "type": "move",
                "move_id": option.get("move_id"),
                "target": target
            }

        elif option.get("type") == "switch":
            return {
                "type": "switch",
                "species": option.get("species")
            }

        elif option.get("type") == "pass":
            return {"type": "pass"}

        return None


def create_agent():
    """Create the heuristic agent."""
    agent = PokemonHeuristicAgent()
    return agent.choose_action
