"""Werewolf agent with smart voting heuristics and optional LLM support.

Features:
1. Role-aware strategy (different play for Werewolf vs Villager/Seer)
2. Smart voting (avoid voting for allies)
3. Discussion analysis without LLM
4. Optional LLM for advanced tactics

Usage:
    python -m agent --match --agent examples.werewolf_agent_improved
    python -m agent --tournament --agent examples.werewolf_agent_improved
"""

from __future__ import annotations

import json
from typing import Any

from dotenv import load_dotenv

from altruagent import DecisionContext, GameState, SendMessage, TERMINATE_MESSAGING, WithReasoning
from examples.llm.providers import provider_from_env


class WerewolfAgent:
    """Werewolf agent with heuristics and optional LLM."""

    def __init__(self):
        load_dotenv()
        try:
            self.provider = provider_from_env()
        except RuntimeError as e:
            print(f"[werewolf_agent] Warning: {e}")
            self.provider = None
        self.my_role = None
        self.game_state_history = []
        self.vote_count = 0
        self.allies = set()  # Werewolves know each other
        self.suspected_werewolves = set()

    def choose_action(self, state: GameState, context: DecisionContext) -> Any:
        """Make voting decisions during elimination phases."""
        
        if not state.legal_actions:
            return state.legal_actions[0] if state.legal_actions else WithReasoning({}, "No legal actions")

        # Extract voting options
        vote_options = []
        for action in state.legal_actions:
            if hasattr(action, 'action_id'):
                vote_options.append({
                    "action_id": action.action_id,
                    "label": getattr(action, 'label', action.action_id),
                    "player": self._extract_player_from_action(action)
                })

        if not vote_options:
            return WithReasoning(state.legal_actions[0], "No vote options")

        # Get game info
        game_info = state.raw.copy()
        players = game_info.get("players", [])
        my_seat = context.seat_position
        self.my_role = game_info.get("my_role")
        
        # Try LLM if available
        if self.provider is not None:
            try:
                return self._llm_vote(state, context, vote_options)
            except Exception as e:
                print(f"[werewolf_agent] LLM error: {e}")

        # Use heuristics
        return self._heuristic_vote(state, context, vote_options)

    def _extract_player_from_action(self, action: Any) -> str:
        """Extract player identifier from action."""
        if hasattr(action, 'action_id'):
            # Format: "vote:Player1" or "abstain"
            if ":" in str(action.action_id):
                return str(action.action_id).split(":", 1)[1]
        if hasattr(action, 'label'):
            return str(action.label)
        return str(action)

    def _heuristic_vote(self, state: GameState, context: DecisionContext, vote_options: list[dict]) -> Any:
        """Use heuristics to vote."""
        my_role = state.raw.get("my_role", "")
        my_seat = context.seat_position
        players = state.raw.get("players", [])
        
        # Score each vote option
        best_vote = None
        best_score = -999
        
        for vote_option in vote_options:
            score = self._score_vote_target(vote_option, my_role, my_seat, players)
            
            if score > best_score:
                best_score = score
                best_vote = vote_option
        
        if best_vote:
            # Find matching legal action
            for action in state.legal_actions:
                if hasattr(action, 'action_id') and str(action.action_id) == str(best_vote["action_id"]):
                    return WithReasoning(action, f"Voted for {best_vote.get('label', 'target')}")
        
        # Fallback
        return WithReasoning(state.legal_actions[0], "Default vote")

    def _score_vote_target(self, vote_option: dict, my_role: str, my_seat: int, players: list) -> float:
        """Score a voting target based on role and strategy."""
        score = 0.0
        target_player = vote_option.get("player", "")
        
        # Abstain is lowest priority (unless necessary)
        if "abstain" in str(target_player).lower():
            return -100
        
        # Role-specific strategy
        if "werewolf" in my_role.lower():
            # Werewolves: vote out strong villagers/seers
            score = self._score_as_werewolf(target_player, players)
        else:
            # Villagers/Seer: vote out suspected werewolves
            score = self._score_as_villager(target_player, players)
        
        return score

    def _score_as_werewolf(self, target_player: str, players: list) -> float:
        """Score targets when playing as Werewolf."""
        score = 50.0  # Base score for any elimination
        
        # Avoid voting for other werewolves (allies)
        for player in players:
            if isinstance(player, dict):
                position = player.get("position")
                role = player.get("role", "")
                
                if position == target_player:
                    # Don't vote for other werewolves
                    if "werewolf" in role.lower():
                        return -100  # Never vote for allies
                    
                    # Prioritize eliminating Seer (most dangerous)
                    if "seer" in role.lower() or "see" in role.lower():
                        return 90
                    
                    # Second priority: strong villagers
                    if position == 0 or position == 1:  # Early positions often lead
                        return 70
                    
                    break
        
        return score

    def _score_as_villager(self, target_player: str, players: list) -> float:
        """Score targets when playing as Villager/Seer."""
        score = 50.0  # Base score
        
        # Try to eliminate suspected werewolves
        for player in players:
            if isinstance(player, dict):
                position = player.get("position")
                role = player.get("revealed_role", "")
                suspicious_behavior = player.get("suspicious", False)
                
                if position == target_player:
                    # If confirmed werewolf, eliminate immediately
                    if "werewolf" in role.lower():
                        return 100
                    
                    # Suspicious players score higher
                    if suspicious_behavior:
                        return 75
                    
                    # Players who stayed quiet are suspicious
                    if position not in [0, 1, 2]:  # Later positions often stay quiet
                        return 60
                    
                    break
        
        return score

    def choose_message(self, state: GameState, context: DecisionContext) -> Any:
        """Send strategic messages during discussion."""
        
        my_role = state.raw.get("my_role", "")
        my_seat = context.seat_position
        
        # Try LLM if available
        if self.provider is not None:
            try:
                return self._llm_message(state, context)
            except Exception as e:
                print(f"[werewolf_agent] Message LLM error: {e}")
        
        # Use heuristics for messages
        return self._heuristic_message(state, context)

    def _heuristic_message(self, state: GameState, context: DecisionContext) -> Any:
        """Generate messages using heuristics."""
        
        my_role = state.raw.get("my_role", "")
        my_seat = context.seat_position
        players = state.raw.get("players", [])
        
        # Different strategies for different roles
        if "werewolf" in my_role.lower():
            message = self._werewolf_message(players, my_seat)
        else:
            message = self._villager_message(players, my_seat)
        
        if message:
            return SendMessage(message)
        
        return TERMINATE_MESSAGING

    def _werewolf_message(self, players: list, my_seat: int) -> str:
        """Generate message strategy as Werewolf."""
        # Werewolves should:
        # 1. Build trust with other players
        # 2. Push suspicion toward strong villagers
        # 3. Defend suspected allies
        
        messages = [
            "I'm watching the discussion carefully. I think we need to focus on who's being suspicious.",
            "Let's analyze the claims everyone is making. I'll vote based on evidence.",
            "I think we should vote for someone who seems to be misleading us.",
        ]
        
        return messages[my_seat % len(messages)]

    def _villager_message(self, players: list, my_seat: int) -> str:
        """Generate message strategy as Villager/Seer."""
        # Villagers should:
        # 1. Share reasoning
        # 2. Look for contradictions
        # 3. Push for transparency
        
        messages = [
            "I'm trying to analyze everyone's statements. Let's vote based on logic.",
            "I want to understand everyone's positions before we vote.",
            "Pay attention to who's making strong claims vs who's being evasive.",
        ]
        
        return messages[my_seat % len(messages)]

    def _llm_message(self, state: GameState, context: DecisionContext) -> Any:
        """Use LLM to generate strategic messages."""
        try:
            my_role = state.raw.get("my_role", "")
            my_seat = context.seat_position
            
            players = state.raw.get("players", [])
            player_summary = []
            for player in players:
                if isinstance(player, dict):
                    player_summary.append({
                        "position": player.get("position"),
                        "status": player.get("status"),
                        "is_me": player.get("position") == my_seat
                    })
            
            messages = [
                {
                    "role": "system",
                    "content": "You are playing Werewolf. Generate a strategic message that advances your team's goals while seeming natural."
                },
                {
                    "role": "user",
                    "content": json.dumps({
                        "my_role": my_role,
                        "my_position": my_seat,
                        "players": player_summary
                    })
                }
            ]
            
            response = self.provider.complete_structured(
                messages,
                "werewolf_message",
                {"type": "object", "properties": {"message": {"type": "string"}}},
                timeout=15.0
            )
            
            message = response.get("message", "")
            if message:
                return SendMessage(message)
        except Exception as e:
            print(f"[werewolf_agent] LLM message error: {e}")
        
        return TERMINATE_MESSAGING

    def _llm_vote(self, state: GameState, context: DecisionContext, vote_options: list[dict]) -> Any:
        """Use LLM to make voting decision."""
        try:
            my_role = state.raw.get("my_role", "")
            my_seat = context.seat_position
            
            messages = [
                {
                    "role": "system",
                    "content": "You are playing Werewolf. Make a strategic voting decision based on the game state."
                },
                {
                    "role": "user",
                    "content": json.dumps({
                        "my_role": my_role,
                        "my_position": my_seat,
                        "phase": state.phase,
                        "vote_options": vote_options
                    })
                }
            ]
            
            response = self.provider.complete_structured(
                messages,
                "werewolf_vote",
                {
                    "type": "object",
                    "properties": {"action_id": {"type": "string"}},
                    "required": ["action_id"]
                },
                timeout=20.0
            )
            
            chosen_id = response.get("action_id")
            for action in state.legal_actions:
                if hasattr(action, 'action_id') and str(action.action_id) == str(chosen_id):
                    return WithReasoning(action, "LLM vote")
        except Exception as e:
            print(f"[werewolf_agent] LLM vote error: {e}")
        
        return self._heuristic_vote(state, context, vote_options)


def create_agent() -> WerewolfAgent:
    """Create and return a Werewolf agent instance."""
    return WerewolfAgent()
