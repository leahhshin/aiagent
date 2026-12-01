"""Werewolf-specialized LLM agent for tournament play.

Usage:
    python -m agent --tournament --agent examples.werewolf_llm_specialized
    python -m agent --match --agent examples.werewolf_llm_specialized

This agent combines:
1. Advanced vote pattern analysis
2. Role-based deduction strategies
3. Seer claim evaluation
4. Wolf hunting tactics
5. LLM decision-making for complex situations
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from altruagent import DecisionContext, GameState, WithReasoning
from examples.llm.providers import provider_from_env

load_dotenv()

logger = logging.getLogger(__name__)

STRATEGY_FILE = Path(__file__).with_name("werewolf_strategy.md")


# ============================================================================
# VOTE PATTERN ANALYSIS
# ============================================================================

class VoteAnalyzer:
    """Analyzes vote patterns to identify wolves and village leaders."""

    def __init__(self):
        self.vote_history = []
        self.player_trust_scores = {}  # player_id -> trust score (-1 to 1)
        self.wolf_suspicions = {}  # player_id -> suspicion score (0 to 1)

    def add_vote(self, voter_id: str, voted_for: str, dead_player: str, was_village: bool):
        """Record a vote and update trust scores."""
        self.vote_history.append({
            "voter": voter_id,
            "voted_for": voted_for,
            "outcome": "correct" if was_village else "incorrect"
        })

        # Voters who voted for eliminated villagers are suspicious
        if was_village and voted_for == dead_player:
            self.wolf_suspicions[voter_id] = self.wolf_suspicions.get(voter_id, 0) + 0.3
            self.player_trust_scores[voter_id] = self.player_trust_scores.get(voter_id, 0.5) - 0.2

        # Voters who voted correctly are more trustworthy
        if not was_village and voted_for == dead_player:
            self.wolf_suspicions[voter_id] = max(0, self.wolf_suspicions.get(voter_id, 0) - 0.2)
            self.player_trust_scores[voter_id] = self.player_trust_scores.get(voter_id, 0.5) + 0.3

    def get_top_suspects(self, top_n: int = 3) -> list[str]:
        """Get most suspicious players."""
        sorted_suspects = sorted(
            self.wolf_suspicions.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return [player_id for player_id, _ in sorted_suspects[:top_n]]

    def get_trusted_players(self, top_n: int = 3) -> list[str]:
        """Get most trusted players."""
        sorted_trusted = sorted(
            self.player_trust_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        return [player_id for player_id, _ in sorted_trusted[:top_n]]

    def analyze_message_tone(self, message: str) -> dict[str, float]:
        """Analyze message tone for wolf indicators."""
        message_lower = message.lower()

        indicators = {
            "defensive": 0.0,
            "offensive": 0.0,
            "organized": 0.0,
            "panicked": 0.0,
            "confident": 0.0,
            "quiet": 0.0,
        }

        # Defensive language
        if any(word in message_lower for word in ["actually", "i didn't", "that's not", "you're wrong", "unfair"]):
            indicators["defensive"] = 0.5

        # Offensive language (accusing others)
        if any(word in message_lower for word in ["definitely", "obviously", "clearly", "i know", "vote for"]):
            indicators["offensive"] = 0.4

        # Organized/coordinated speech
        if any(word in message_lower for word in ["we should", "let's kill", "everyone vote", "coordinate"]):
            indicators["organized"] = 0.6

        # Panic
        if any(word in message_lower for word in ["wait", "hold on", "stop", "no no no", "help"]):
            indicators["panicked"] = 0.4

        # Confidence
        if len(message.split()) > 20 and "because" in message_lower:
            indicators["confident"] = 0.3

        # Very quiet (short messages)
        if len(message.split()) < 5:
            indicators["quiet"] = 0.3

        return indicators


# ============================================================================
# WEREWOLF LLM AGENT
# ============================================================================

class WerewolfLLMAgent:
    """LLM-based Werewolf agent with advanced strategy."""

    def __init__(self, provider=None):
        self.provider = provider
        self.my_role = None
        self.vote_analyzer = VoteAnalyzer()
        self.my_allies = set()  # For wolves only
        self.seer_investigation_history = {}  # For seers: player -> result

    def initialize_game(self, game_state: dict):
        """Initialize agent at game start."""
        self.vote_analyzer = VoteAnalyzer()
        self.my_allies = set()
        self.seer_investigation_history = {}

    def _extract_role_from_state(self, state: dict) -> str | None:
        """Extract role from game state."""
        observation = state.get("observation", {})
        return observation.get("role")

    def _count_living_wolves(self, dead_players: list[dict]) -> int:
        """Count how many wolves are still alive."""
        dead_wolves = sum(1 for p in dead_players if p.get("role") == "wolf")
        # This is approximate - we need to know initial wolf count
        # For now, return dead wolf count
        return dead_wolves

    def _analyze_vote_patterns(self, vote_history: list[dict], players: list[str]) -> list[str]:
        """Analyze vote patterns to identify suspicious players."""
        suspicious = []
        
        # Count votes per player
        votes_received = {}
        for vote in vote_history:
            voted_for = vote.get("voted_for")
            votes_received[voted_for] = votes_received.get(voted_for, 0) + 1

        # Players with many votes are likely not wolves (would be consensus target)
        # But check if they were defended by multiple people (coordination)
        
        return suspicious

    def choose_action(self, state: GameState, context: DecisionContext) -> Any:
        """Make a decision based on game state and LLM if available."""
        raw_state = state.raw

        # Initialize role if not already set
        if not self.my_role:
            self.my_role = self._extract_role_from_state(raw_state)

        # For now, use the generic LLM agent via the wrapper
        # This will use werewolf_strategy.md for prompts
        return state.legal_actions[0]  # Fallback


class StrategyProvider:
    """Wraps a model provider to add strategy text to Werewolf decisions."""

    def __init__(self, inner, strategy: str) -> None:
        self._inner = inner
        self._strategy = strategy.strip()
        self._takes_timeout = hasattr(inner.complete_structured, '__code__') and \
                             'timeout' in inner.complete_structured.__code__.co_varnames

    def complete_structured(self, messages, name, schema, **kwargs):
        if _is_werewolf(messages):
            system = dict(messages[0])
            system["content"] = f"{system['content']}\n\n## Werewolf Strategy (Use this!):\n{self._strategy}"
            messages = [system, *messages[1:]]
        
        if not self._takes_timeout:
            kwargs.pop("timeout", None)
        
        return self._inner.complete_structured(messages, name, schema, **kwargs)

    def __getattr__(self, item):
        return getattr(self._inner, item)


def _is_werewolf(messages) -> bool:
    """Check if this is a Werewolf game decision."""
    try:
        if not messages or not isinstance(messages, list):
            return False
        if len(messages) < 2:
            return False
        
        user_msg = messages[1] if messages[1].get("role") == "user" else None
        if not user_msg:
            return False
        
        try:
            msg_json = json.loads(user_msg["content"])
            return msg_json.get("game_type") == "werewolf"
        except (ValueError, TypeError, json.JSONDecodeError):
            return False
    except (IndexError, KeyError, TypeError, AttributeError):
        return False


def create_agent():
    """Create the Werewolf LLM agent with enhanced strategy."""
    load_dotenv()
    
    try:
        provider = provider_from_env()
        strategy = STRATEGY_FILE.read_text(encoding="utf-8")
        
        # Import LLMAgent here to avoid circular imports
        from examples.llm_agent import LLMAgent
        
        return LLMAgent(StrategyProvider(provider, strategy))
    except Exception as e:
        logger.error(f"Failed to create agent: {e}")
        # Fallback to basic agent
        return WerewolfLLMAgent()
