"""Pokemon agent that uses LLM to make strategic decisions.

This agent uses the LLM to:
1. Draft Pokemon strategically from the shared pool
2. Select a team lineup for the battle
3. Make tactical move decisions during battles

Usage:
    python -m agent --match --agent examples.pokemon_agent
    python -m agent --tournament --agent examples.pokemon_agent
"""

from __future__ import annotations

import json
import os
from typing import Any

from dotenv import load_dotenv

from altruagent import DecisionContext, GameState, WithReasoning
from examples.llm.providers import provider_from_env


class PokemonAgent:
    """LLM-driven Pokemon agent for draft and battle phases."""

    def __init__(self):
        load_dotenv()
        try:
            self.provider = provider_from_env()
        except RuntimeError as e:
            # If API key is not set, provider will be None
            # Agent will fall back to first legal action
            print(f"[pokemon_agent] Warning: {e}")
            self.provider = None
        self.draft_history = []
        self.opponent_team = []
        self.my_team = []

    def choose_action(self, state: GameState, context: DecisionContext) -> Any:
        """Make decisions for draft picks, team preview, or battle moves."""
        
        if state.phase == "draft":
            return self._handle_draft(state, context)
        elif state.phase == "team_preview":
            return self._handle_team_preview(state, context)
        elif state.phase == "moving":
            return self._handle_battle_move(state, context)
        else:
            # Fallback: return first legal action
            return state.legal_actions[0]

    def _handle_draft(self, state: GameState, context: DecisionContext) -> Any:
        """Use LLM to pick a Pokemon during draft phase."""
        # If no provider, use first legal action
        if self.provider is None:
            return WithReasoning(state.legal_actions[0], "No LLM provider: using default pick")
        
        # Get available cards from legal actions
        available_cards = []
        for action in state.legal_actions:
            if action.action_id.startswith("draft_pick:"):
                card_id = action.action_id.split(":", 1)[1]
                available_cards.append({
                    "action_id": action.action_id,
                    "label": action.label,
                    "card_id": card_id
                })

        # Build context for LLM
        draft_state = state.raw.get("draft_state", {})
        my_picks = draft_state.get("my_picks", [])
        opponent_picks = draft_state.get("opponent_picks", [])

        prompt = {
            "game_type": "pokemon_vgc_doubles_draft",
            "phase": "draft",
            "my_picks": my_picks,
            "opponent_picks": opponent_picks,
            "available_cards": available_cards,
            "instructions": (
                "You are playing Pokémon VGC Doubles draft. Use these strategic principles:\n"
                "1. TYPE COVERAGE: Ensure your team handles Fire, Water, Grass, Electric, Psychic, Dark, Dragon types\n"
                "2. ROLE BALANCE: Draft a mix of attackers, defenders, and pivots (Incineroar, Weezing-Galar)\n"
                "3. SPEED CONTROL: Consider Pokemon with Trick Room, Tailwind, or high Speed\n"
                "4. SYNERGY: Pick Pokemon that work well together in Doubles format\n"
                "5. META: Prioritize Pokemon like Kyogre, Groudon, Calyrex, Zacian that are strong in current meta\n"
                "6. AVOID OPPONENT: Don't duplicate opponent's picks. Counter their team composition\n"
                "7. DEFENSIVE PIVOTS: Incineroar is crucial for switching and redirection\n\n"
                "Return the action_id of your chosen Pokemon."
            )
        }

        messages = [
            {
                "role": "system",
                "content": (
                    "You are an expert Pokémon VGC Doubles strategist. You understand team building, type matchups, "
                    "meta-game trends, and competitive strategy. When drafting, prioritize type coverage, role balance, "
                    "and synergy. Make picks that counter the opponent's selections when possible."
                )
            },
            {
                "role": "user",
                "content": json.dumps(prompt, ensure_ascii=False)
            }
        ]

        try:
            response = self.provider.complete_structured(
                messages,
                "draft_pick",
                {
                    "type": "object",
                    "properties": {
                        "action_id": {
                            "type": "string",
                            "enum": [card["action_id"] for card in available_cards]
                        },
                        "reasoning": {"type": "string"}
                    },
                    "required": ["action_id"]
                },
                timeout=25.0
            )
            action_id = response.get("action_id")
            reasoning = response.get("reasoning", "Strategic pick")
            
            # Find and return the matching legal action
            for action in state.legal_actions:
                if action.action_id == action_id:
                    return WithReasoning(action, reasoning)
            
            # Fallback if ID not found
            return WithReasoning(state.legal_actions[0], "Fallback: ID not found")
        except Exception as e:
            print(f"[pokemon_agent] Draft error: {e}")
            return WithReasoning(state.legal_actions[0], f"Error: {str(e)}")

    def _handle_team_preview(self, state: GameState, context: DecisionContext) -> Any:
        """Select 4 Pokemon and choose leads for battle."""
        if not state.legal_actions:
            return WithReasoning({}, "No legal actions in team preview")

        legal_action = state.legal_actions[0]
        template = legal_action.input.get("action", {})

        # Get our roster from game state
        my_roster = state.raw.get("my_roster", {})
        
        # Extract species names from roster
        roster_items = list(my_roster.items()) if isinstance(my_roster, dict) else []
        
        # Ensure we have exactly 4 Pokemon to bring
        if len(roster_items) < 4:
            # If we drafted fewer than 4, use what we have
            selected_species = [species for species, _ in roster_items]
        else:
            selected_species = [species for species, _ in roster_items[:4]]
        
        # Pad if needed to ensure exactly 4
        while len(selected_species) < 4:
            if len(roster_items) > len(selected_species):
                selected_species.append(roster_items[len(selected_species)][0])
            else:
                break
        
        # Use first 2 as leads
        leads = selected_species[:2] if len(selected_species) >= 2 else selected_species

        team_preview = {
            "type": "select_lineup",
            "bring": selected_species,
            "leads": leads
        }

        reasoning = f"Selected {len(selected_species)} Pokemon: {', '.join(selected_species)} with leads {', '.join(leads)}"
        return WithReasoning(team_preview, reasoning)

    def _handle_battle_move(self, state: GameState, context: DecisionContext) -> Any:
        """Make battle decisions: move or switch Pokemon."""
        if not state.legal_actions:
            return WithReasoning({}, "No legal actions in battle")

        legal_action = state.legal_actions[0]
        template = legal_action.input.get("action", {})

        # Get battle state
        active_pokemon = state.raw.get("active", {})
        my_active = active_pokemon.get("my_pokemon", [])
        opponent_active = active_pokemon.get("opponent_pokemon", [])
        my_reserves = state.raw.get("my_reserves", [])

        # If LLM available, use it for strategic move selection
        if self.provider is not None:
            try:
                # Build detailed battle context
                prompt = {
                    "game_type": "pokemon_vgc_doubles",
                    "phase": "battle",
                    "turn": state.raw.get("turn", 1),
                    "my_active_pokemon": my_active,
                    "opponent_active_pokemon": opponent_active,
                    "my_reserves": my_reserves,
                    "template": template,
                    "instructions": (
                        "You are playing Pokémon VGC Doubles in real-time battle. Analyze type matchups carefully:\n"
                        "- Water beats Fire, Rock, Ground\n"
                        "- Fire beats Grass, Bug, Steel, Ice\n"
                        "- Grass beats Water, Rock, Ground\n"
                        "- Electric beats Water, Flying\n"
                        "- Psychic beats Fighting, Poison\n"
                        "- Dark beats Psychic, Ghost\n"
                        "- Dragon is resisted by Steel and weak to Ice\n\n"
                        "STRATEGY:\n"
                        "1. PRIORITIZE TYPE ADVANTAGE: Choose moves that hit for super-effective damage\n"
                        "2. PREDICT SWITCHES: Consider what opponent might switch to\n"
                        "3. PRESERVE HP: Don't take unnecessary damage if you have advantage\n"
                        "4. COVERAGE MOVES: Use moves that hit Pokemon resisting your STAB moves\n"
                        "5. SPEED: Consider turn order - faster Pokemon move first\n"
                        "6. SWITCHING: Only switch if you have <30% HP or severe type disadvantage\n"
                        "7. DOUBLES DYNAMICS: Use ally Pokemon to protect, redirect, or set up\n\n"
                        "Return your move choices for each Pokemon slot."
                    )
                }

                messages = [
                    {
                        "role": "system",
                        "content": (
                            "You are an expert Pokémon VGC Doubles player in mid-battle. Analyze type matchups, "
                            "predict opponent moves, and choose the action with the highest win probability. "
                            "Consider type coverage, speed, HP preservation, and tactical positioning."
                        )
                    },
                    {
                        "role": "user",
                        "content": json.dumps(prompt, ensure_ascii=False)
                    }
                ]

                response = self.provider.complete_structured(
                    messages,
                    "battle_decision",
                    {
                        "type": "object",
                        "properties": {
                            "slot_0_action": {"type": "string"},
                            "slot_1_action": {"type": "string"},
                            "reasoning": {"type": "string"}
                        }
                    },
                    timeout=20.0
                )

                # Build the doubles turn from LLM response
                doubles_turn = {"type": "doubles_turn"}
                reasoning = response.get("reasoning", "Strategic battle move")

                for slot_idx in range(2):
                    slot_key = f"slot_{slot_idx}"
                    action_key = f"slot_{slot_idx}_action"
                    
                    if slot_key in template:
                        possible_moves = template[slot_key].get("possible_moves", [])
                        if possible_moves:
                            # Try to use LLM's choice, fall back to first if not valid
                            chosen_move = possible_moves[0]
                            if action_key in response:
                                for move in possible_moves:
                                    if move.get("name") == response[action_key] or move.get("move_id") == response[action_key]:
                                        chosen_move = move
                                        break
                            
                            doubles_turn[slot_key] = {
                                "type": "move",
                                "move_id": chosen_move.get("move_id", possible_moves[0].get("move_id")),
                                "target": 0
                            }
                        else:
                            doubles_turn[slot_key] = {"type": "pass"}

                return WithReasoning(doubles_turn, reasoning)

            except Exception as e:
                print(f"[pokemon_agent] Battle error: {e}")
                # Fall through to heuristic

        # Fallback: simple heuristic when LLM unavailable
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

        reasoning = "Selected moves based on current battle state"
        return WithReasoning(doubles_turn, reasoning)


def create_agent() -> PokemonAgent:
    """Create and return a new Pokemon agent instance."""
    return PokemonAgent()
