"""Werewolf agent optimized for MAXIMUM LLM usage on every decision.

This is an enhanced version of werewolf_llm_agent.py that:
1. Uses LLM for EVERY decision (not just message strategy)
2. Provides structured decision context to LLM
3. Requests reasoning & confidence scores
4. Makes complex strategic calculations
5. Adapts strategy based on game state

Usage:
    python -m agent --tournament --agent examples.werewolf_llm_optimized
    python -m agent --match --agent examples.werewolf_llm_optimized

The LLM is asked to handle:
- Voting decisions (who to eliminate) with reasoning
- Message composition (what to say each turn)
- Role identification (who's wolf vs villager)
- Coalition building (working with allies)
- Deception tactics (if playing as wolf)
- Risk assessment (which votes are safest)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from examples.llm.providers import provider_from_env
from examples.llm_agent import LLMAgent, _accepts_timeout

STRATEGY_FILE = Path(__file__).with_name("werewolf_strategy_llm_optimized.md")


class LLMOptimizedProvider:
    """Enhanced provider that uses LLM for strategic decision-making."""

    def __init__(self, inner, strategy: str) -> None:
        self._inner = inner
        self._strategy = strategy.strip()
        self._takes_timeout = _accepts_timeout(inner)

    def complete_structured(self, messages, name, schema, **kwargs):
        """Intercept ALL Werewolf decisions and add strategic context."""
        if _is_werewolf(messages):
            system = dict(messages[0])
            enhanced_system = self._enhance_system_message(
                system["content"],
                messages,
                name,
                schema
            )
            system["content"] = enhanced_system
            messages = [system, *messages[1:]]
        
        if not self._takes_timeout:
            kwargs.pop("timeout", None)
        return self._inner.complete_structured(messages, name, schema, **kwargs)

    def _enhance_system_message(
        self,
        base_system: str,
        messages: list,
        decision_name: str,
        schema: dict
    ) -> str:
        """Add strategic context based on decision type."""
        
        # Extract game state from latest message
        try:
            game_state = json.loads(messages[-1]["content"])
        except (json.JSONDecodeError, KeyError, TypeError):
            game_state = {}

        enhancements = f"""
{base_system}

## STRATEGIC WEREWOLF OPTIMIZATION

Base Strategy:
{self._strategy}

---

## DECISION CONTEXT & ANALYSIS FRAMEWORK

**Decision Type:** {decision_name}

**Your Role:** {game_state.get("your_role", "unknown")}

**Game Phase:** {self._get_phase(game_state)}

**Living Players:** {len(game_state.get("living", []))}

**Wolves Alive:** {self._count_wolves(game_state.get("living", []))}

**Current Threat Level:** {self._assess_threat(game_state)}

---

## REQUIRED ANALYSIS (DO THIS FOR EVERY DECISION)

1. **Voting Analysis** (if voting decision):
   - Who votes with whom? (alliance detection)
   - Who targeted dead villagers? (suspicious)
   - Who targeted dead wolves? (trustworthy)
   - What's your safest vote that won't expose you?

2. **Message Strategy** (if messaging decision):
   - What evidence can you cite? (reference voting patterns)
   - How can you seem trustworthy? (use objective facts)
   - What should you NOT say? (avoid revealing tells)
   - How many messages should you send? (5-10 minimum)

3. **Risk Assessment** (all decisions):
   - Confidence level in your decision (0-100%)
   - What could go wrong? (counter-arguments)
   - How will others react? (prediction)
   - Is this move suspicious? (self-evaluate)

4. **Role-Based Strategy** (critical!):
   - **If VILLAGER:** Build consensus around evidence. Push seer claims. Unite against wolves.
   - **If SEER:** Share evidence carefully. Test trustworthiness before revealing. Coordinate with proven allies.
   - **If WOLF:** Blend in with villages. Question seer claims. Defend fellow wolves subtly. Never seem coordinated.

---

## VOTING DECISION - WHAT TO ANALYZE

If this is a VOTE decision, analyze:

1. **Vote History Analysis:**
   - Track all previous votes (reference vote_history)
   - Who voted for dead villagers? (SUSPICIOUS)
   - Who voted for dead wolves? (TRUSTWORTHY)
   - Who always votes with same person? (COORDINATED)

2. **Current Voting Patterns:**
   - Are people forming a consensus?
   - Is there a clear target emerging?
   - Who's backing each candidate?
   - Would your vote seem coordinated with wolves?

3. **Risk vs Reward:**
   - Voting for the leading target = safe (blend in)
   - Voting for alternative = risky (look suspicious) BUT shows independent thinking
   - Voting for quiet player = obvious herding (wolf tactic, avoid this)
   - Voting with seer claim = builds consensus (if confident in seer)

4. **Decision:**
   - Return your vote with confidence level (0-100%)
   - Explain reasoning in terms of evidence
   - Note if this vote is risky and why you're taking the risk

---

## MESSAGING DECISION - WHAT TO OPTIMIZE

If this is a MESSAGE decision, optimize for:

1. **Evidence-Based Content:**
   - Reference specific voting patterns
   - Cite claim inconsistencies
   - Note coordination patterns
   - Ask follow-up questions on evidence

2. **Participation Level:**
   - Are you sending 5-10+ messages per round?
   - Is each message SHORT (1 sentence)?
   - Does each message add NEW information?
   - Are you responding to others' points?

3. **Deception vs Honesty:**
   - **If villager:** Be direct, build consensus, push for action
   - **If wolf:** Be subtle, ask questions, plant doubt, defend allies
   - Avoid suspicious patterns (too quiet, herding, repetition)

4. **Social Strategy:**
   - Build alliance with key players
   - Support credible players (seer, good analyzers)
   - Question suspicious players (but with evidence)
   - Stay engaged (more messages = less suspicion)

---

## DECISION RESPONSE FORMAT

After analyzing, respond with:

{{
  "decision": "<your_decision>",
  "reasoning": "<explain_your_strategic_analysis>",
  "confidence": <0-100>,
  "risk_level": "<low|medium|high>",
  "alternative_considered": "<what_else_you_thought_about>",
  ...
}}

**CRITICAL:** Always include "reasoning" and "confidence" so we can audit your decisions.

---

## WINNING PRINCIPLES (Remember These!)

1. **Speed > Perfection** - Act decisively, verify later
2. **Evidence > Intuition** - Base decisions on voting patterns, not hunches
3. **Unity > Individual** - Build consensus around clear targets
4. **Adapt > Repeat** - Change strategy if it's not working
5. **Confidence > Caution** - Project certainty (reduces suspicion)

---
"""
        return enhancements

    def _get_phase(self, game_state: dict) -> str:
        """Determine current game phase."""
        if game_state.get("phase") == "discussion":
            return "DISCUSSION PHASE (messaging & voting)"
        elif game_state.get("phase") == "night":
            return "NIGHT PHASE (wolves voting, seer investigating)"
        elif game_state.get("phase") == "day":
            return "DAY PHASE (discussing & voting)"
        return "Unknown phase"

    def _count_wolves(self, living: list) -> int:
        """Count how many wolves are still alive."""
        return sum(1 for p in living if isinstance(p, dict) and p.get("role") == "wolf")

    def _assess_threat(self, game_state: dict) -> str:
        """Assess current threat level to village."""
        living = game_state.get("living", [])
        wolves = self._count_wolves(living)
        total = len(living)
        
        if wolves >= total / 2:
            return "CRITICAL - Wolves will win soon! Act fast!"
        elif wolves >= total / 3:
            return "HIGH - Wolves have advantage, need consensus now"
        elif wolves >= 2:
            return "MEDIUM - Manageable but need good strategy"
        else:
            return "LOW - Village has clear advantage"

    def __getattr__(self, item):
        """Pass through any other attributes."""
        return getattr(self._inner, item)


def _is_werewolf(messages) -> bool:
    """Check if this is a Werewolf game decision."""
    try:
        return (
            messages[0]["role"] == "system" and
            json.loads(messages[1]["content"]).get("game_type") == "werewolf"
        )
    except (IndexError, KeyError, TypeError, ValueError, AttributeError):
        return False


def create_agent() -> LLMAgent:
    """Create the LLM-optimized Werewolf agent."""
    load_dotenv()
    strategy = STRATEGY_FILE.read_text(encoding="utf-8")
    return LLMAgent(LLMOptimizedProvider(provider_from_env(), strategy))
