"""Advanced Werewolf agent with game-theoretic strategy and belief estimation.

Uses TWO strategy files:
1. werewolf_strategy.md (basic discussion tactics)
2. werewolf_advanced_strategy.md (game theory, deception, role estimation)

Combines them for sophisticated play:
- Role & belief estimation for each player
- Tactical move abstraction (accuse, probe, claim, echo, etc.)
- Separate action & speech decisions
- Calibrated lying (wolves only)
- Information prioritization
- Vote parity awareness

Usage:
    python -m agent --tournament --agent examples.werewolf_advanced_llm_agent
    python -m agent --match --agent examples.werewolf_advanced_llm_agent
"""

from __future__ import annotations

import json
from pathlib import Path

from dotenv import load_dotenv

from examples.llm.providers import provider_from_env
from examples.llm_agent import LLMAgent, _accepts_timeout

BASIC_STRATEGY = Path(__file__).with_name("werewolf_strategy.md")
ADVANCED_STRATEGY = Path(__file__).with_name("werewolf_advanced_strategy.md")


class AdvancedStrategyProvider:
    """Wraps a model provider. On a Werewolf decision it adds BOTH basic and advanced
    strategy text to the system message. Every other call goes through unchanged."""

    def __init__(self, inner, basic_strategy: str, advanced_strategy: str) -> None:
        self._inner = inner
        self._basic = basic_strategy.strip()
        self._advanced = advanced_strategy.strip()
        self._takes_timeout = _accepts_timeout(inner)

    def complete_structured(self, messages, name, schema, **kwargs):
        if _is_werewolf(messages):
            system = dict(messages[0])
            combined = f"""{system['content']}

HOW TO PLAY WEREWOLF - BASIC TACTICS (Discussion & Voting):
{self._basic}

HOW TO PLAY WEREWOLF - ADVANCED TACTICS (Game Theory & Deception):
{self._advanced}

INTEGRATION: Use basic tactics for natural discussion flow. Use advanced tactics for strategic decision-making (confidence scores, role estimation, tactical moves, parity awareness).
"""
            system["content"] = combined
            messages = [system, *messages[1:]]  # a copy: the caller's list is left alone
        if not self._takes_timeout:
            kwargs.pop("timeout", None)
        return self._inner.complete_structured(messages, name, schema, **kwargs)

    def __getattr__(self, item):  # anything else a game's player asks of the provider
        return getattr(self._inner, item)


def _is_werewolf(messages) -> bool:
    """The agent's first user message is JSON that carries the game type."""
    try:
        return messages[0]["role"] == "system" and json.loads(messages[1]["content"]).get("game_type") == "werewolf"
    except (IndexError, KeyError, TypeError, ValueError, AttributeError):
        return False


def create_agent() -> LLMAgent:
    load_dotenv()  # no-op if already loaded; never overrides real env vars
    basic_strategy = BASIC_STRATEGY.read_text(encoding="utf-8")
    advanced_strategy = ADVANCED_STRATEGY.read_text(encoding="utf-8")
    return LLMAgent(AdvancedStrategyProvider(provider_from_env(), basic_strategy, advanced_strategy))
