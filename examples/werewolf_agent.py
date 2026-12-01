"""Werewolf agent that uses LLM for discussion and voting decisions.

This agent uses the LLM to:
1. Analyze player claims and behavior during discussions
2. Vote strategically based on role and game state
3. Send messages that help advance its team's goals

Usage:
    python -m agent --match --agent examples.werewolf_agent
    python -m agent --tournament --agent examples.werewolf_agent
"""

from __future__ import annotations

import json
from typing import Any

from dotenv import load_dotenv

from altruagent import DecisionContext, GameState, SendMessage, TERMINATE_MESSAGING, WithReasoning
from examples.llm.providers import provider_from_env


class WerewolfAgent:
    """LLM-driven Werewolf agent for discussion and voting."""

    def __init__(self):
        load_dotenv()
        try:
            self.provider = provider_from_env()
        except RuntimeError as e:
            # If API key is not set, provider will be None
            # Agent will fall back to first legal action
            print(f"[werewolf_agent] Warning: {e}")
            self.provider = None
        self.my_role = None
        self.game_state_history = []
        self.vote_count = 0

    def choose_action(self, state: GameState, context: DecisionContext) -> Any:
        """Make voting decisions during elimination phases."""
        
        if not state.legal_actions:
            return state.legal_actions[0] if state.legal_actions else WithReasoning({}, "No legal actions")

        # If no provider, use first legal action
        if self.provider is None:
            return WithReasoning(state.legal_actions[0], "No LLM provider: using default vote")

        legal_action = state.legal_actions[0]
        
        # Extract voting options
        vote_options = []
        for action in state.legal_actions:
            if hasattr(action, 'action_id'):
                vote_options.append({
                    "action_id": action.action_id,
                    "label": getattr(action, 'label', action.action_id)
                })

        if not vote_options:
            return WithReasoning(state.legal_actions[0], "Using default action")

        # Build game analysis for LLM
        game_info = state.raw.copy()
        players = game_info.get("players", [])
        my_seat = context.seat_position
        self.my_role = game_info.get("my_role")
        
        # Build player summary
        player_summary = []
        for player in players:
            if isinstance(player, dict):
                position = player.get("position")
                status = player.get("status", "alive")
                revealed_role = player.get("revealed_role")
                player_summary.append({
                    "position": position,
                    "status": status,
                    "revealed_role": revealed_role,
                    "is_me": position == my_seat
                })

        # Get recent messages
        recent_messages = state.new_messages[-10:] if hasattr(state, 'new_messages') else []
        message_history = []
        for msg in recent_messages:
            message_history.append({
                "from": f"Player{msg.sender}",
                "content": msg.content
            })

        prompt = {
            "game_type": "werewolf",
            "my_role": self.my_role,
            "my_position": my_seat,
            "phase": state.phase,
            "players": player_summary,
            "recent_discussion": message_history,
            "vote_options": vote_options,
            "instructions": self._get_strategy_instructions()
        }

        messages = [
            {
                "role": "system",
                "content": "You are playing Werewolf. Analyze the discussion, player behavior, and claims to make optimal voting decisions."
            },
            {
                "role": "user",
                "content": json.dumps(prompt, ensure_ascii=False)
            }
        ]

        try:
            response = self.provider.complete_structured(
                messages,
                "vote",
                {
                    "type": "object",
                    "properties": {
                        "action_id": {
                            "type": "string",
                            "enum": [opt["action_id"] for opt in vote_options]
                        },
                        "reasoning": {"type": "string"}
                    },
                    "required": ["action_id"]
                }
            )
            action_id = response.get("action_id")
            reasoning = response.get("reasoning", "Strategic vote")
            
            # Find and return the matching legal action
            for action in state.legal_actions:
                if action.action_id == action_id:
                    return WithReasoning(action, reasoning)
            
            # Fallback
            return WithReasoning(state.legal_actions[0], "Fallback: ID not found")
        except Exception as e:
            print(f"[werewolf_agent] Vote error: {e}")
            return WithReasoning(state.legal_actions[0], f"Error: {str(e)}")

    def choose_message(self, state: GameState, context: DecisionContext) -> Any:
        """Send strategic messages during discussion phases."""
        
        # If no provider, end discussion
        if self.provider is None:
            return TERMINATE_MESSAGING
        
        # Get game state info
        game_info = state.raw.copy()
        my_seat = context.seat_position
        my_role = game_info.get("my_role", "unknown")
        players = game_info.get("players", [])
        
        # Build player analysis
        player_summary = []
        for player in players:
            if isinstance(player, dict):
                player_summary.append({
                    "position": player.get("position"),
                    "status": player.get("status"),
                    "revealed_role": player.get("revealed_role")
                })

        # Get recent discussion
        recent_messages = state.new_messages[-5:] if hasattr(state, 'new_messages') else []
        message_history = [
            {"from": f"Player{msg.sender}", "content": msg.content}
            for msg in recent_messages
        ]

        prompt = {
            "game_type": "werewolf",
            "my_role": my_role,
            "my_position": my_seat,
            "phase": state.phase,
            "players": player_summary,
            "recent_messages": message_history,
            "instructions": "Decide whether to send a message or end the discussion. If sending a message, provide strategic communication that helps your team. Keep messages under 40 words."
        }

        messages = [
            {
                "role": "system",
                "content": "You are playing Werewolf. During discussion, communicate strategically to find wolves (or survive if you are a wolf) while staying within word limits."
            },
            {
                "role": "user",
                "content": json.dumps(prompt, ensure_ascii=False)
            }
        ]

        try:
            response = self.provider.complete_structured(
                messages,
                "message",
                {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": ["send", "end"]
                        },
                        "message": {"type": "string"},
                        "reasoning": {"type": "string"}
                    },
                    "required": ["action"]
                }
            )
            
            action = response.get("action", "end")
            reasoning = response.get("reasoning", "")
            
            if action == "end":
                return TERMINATE_MESSAGING
            
            message_text = str(response.get("message", "")).strip()[:280]
            if message_text:
                return SendMessage(message_text)
            else:
                return TERMINATE_MESSAGING
                
        except Exception as e:
            print(f"[werewolf_agent] Message error: {e}")
            return TERMINATE_MESSAGING

    def _get_strategy_instructions(self) -> str:
        """Return strategy instructions based on role."""
        if self.my_role == "werewolf":
            return (
                "You are a Werewolf. Your goal is to eliminate all Villagers and the Seer. "
                "Vote strategically to protect other wolves and eliminate potential threats. "
                "Look for contradictions in claims and inconsistent voting patterns."
            )
        elif self.my_role == "seer":
            return (
                "You are the Seer. Your goal is to identify and eliminate all Werewolves. "
                "You have already checked some players and know their roles. Use this information "
                "strategically to guide the village to victory. Be careful not to reveal too much."
            )
        else:  # villager
            return (
                "You are a Villager. Your goal is to find and eliminate the Werewolves. "
                "Analyze player behavior, look for suspicious voting patterns, and check claims "
                "against revealed information. Work with other players to identify wolves."
            )


def create_agent() -> WerewolfAgent:
    """Create and return a new Werewolf agent instance."""
    return WerewolfAgent()
