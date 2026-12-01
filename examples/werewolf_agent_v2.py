"""
Enhanced Werewolf Agent V2 with strategic decision-making.

This agent uses:
- Role-based strategy selection
- Coalition building
- Communication analysis
- Risk assessment for accusations
- Voting strategy optimization
"""

import random
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class WerewolfAgentV2:
    """Enhanced Werewolf agent with strategic gameplay."""

    # Role strategy patterns
    ROLE_STRATEGIES = {
        "villager": {
            "day_goal": "identify_werewolves",
            "night_goal": "survival",
            "risk_tolerance": 0.5,
        },
        "seer": {
            "day_goal": "protect_village",
            "night_goal": "identify_threats",
            "risk_tolerance": 0.3,
        },
        "werewolf": {
            "day_goal": "blend_in",
            "night_goal": "eliminate_threat",
            "risk_tolerance": 0.7,
        },
    }

    # Communication scoring weights
    COMMUNICATION_WEIGHTS = {
        "confidence": 0.3,
        "consistency": 0.25,
        "reasoning_quality": 0.25,
        "suspicion_flags": -0.2,
    }

    # Suspicion indicators (flags that suggest werewolf)
    SUSPICION_FLAGS = {
        "sudden_accusations": 2.0,
        "defensive_behavior": 1.5,
        "inconsistency": 2.0,
        "silence": 0.5,
        "bandwagon": 1.0,
        "blame_shifting": 1.5,
    }

    def __init__(self):
        """Initialize enhanced Werewolf agent."""
        self.my_role: Optional[str] = None
        self.phase: Optional[str] = None
        
        # Player tracking
        self.player_profiles = {}  # player_id -> profile
        self.vote_history = {}  # player_id -> votes cast
        self.accusation_history = {}  # player_id -> accusations made
        self.communication_history = {}  # player_id -> messages
        
        # Game state
        self.alive_players = set()
        self.eliminated_players = {}  # player_id -> reason
        self.suspected_werewolves = []
        self.player_id = None

    def initialize_game(self):
        """Initialize tracking at game start."""
        self.player_profiles = {}
        self.vote_history = {}
        self.accusation_history = {}
        self.communication_history = {}
        self.alive_players = set()
        self.eliminated_players = {}
        self.suspected_werewolves = []

    def on_role_assigned(self, role: str):
        """Called when role is assigned at game start."""
        self.my_role = role
        logger.info(f"🎭 Assigned role: {role}")
        
        # Initialize strategy based on role
        strategy = self.ROLE_STRATEGIES.get(role, {})
        logger.info(f"📋 Strategy for {role}: {strategy}")

    def on_player_joined(self, player_id: str, name: str):
        """Track new player."""
        self.alive_players.add(player_id)
        self.player_profiles[player_id] = {
            "name": name,
            "trust_score": 0.5,  # Neutral initially
            "vote_patterns": [],
            "accusations": [],
            "defensive_count": 0,
            "confidence_level": 0.5,
            "consistency_score": 1.0,
            "suspicion_flags": [],
        }
        logger.info(f"👤 Player joined: {name} ({player_id})")

    def on_player_message(self, player_id: str, message: str):
        """Analyze player communication."""
        if player_id not in self.player_profiles:
            return

        profile = self.player_profiles[player_id]
        
        # Track message
        if player_id not in self.communication_history:
            self.communication_history[player_id] = []
        self.communication_history[player_id].append(message)

        # Analyze for suspicion indicators
        self._analyze_message(player_id, message)

    def _analyze_message(self, player_id: str, message: str):
        """Analyze a message for suspicion indicators."""
        profile = self.player_profiles[player_id]
        message_lower = message.lower()

        # Check for suspicion flags
        if any(accusation in message_lower for accusation in ["werewolf", "wolf", "killer"]):
            if "sudden" in message_lower or message.count("!") > 2:
                profile["suspicion_flags"].append("sudden_accusations")
                profile["trust_score"] -= 0.1

        if any(defense in message_lower for defense in ["not", "innocent", "trust me"]):
            profile["defensive_count"] += 1
            if profile["defensive_count"] > 3:
                profile["suspicion_flags"].append("defensive_behavior")
                profile["trust_score"] -= 0.05

        # Consistency check
        if player_id in self.accusation_history:
            recent_accusations = self.accusation_history[player_id][-3:]
            if len(set(recent_accusations)) != len(recent_accusations):
                profile["suspicion_flags"].append("inconsistency")
                profile["trust_score"] -= 0.1

        # Confidence scoring
        if "!" in message or "clearly" in message_lower or "definitely" in message_lower:
            profile["confidence_level"] = min(1.0, profile["confidence_level"] + 0.1)
        elif "maybe" in message_lower or "possibly" in message_lower:
            profile["confidence_level"] = max(0.0, profile["confidence_level"] - 0.1)

    def get_vote(self) -> str:
        """Make voting decision during day phase."""
        if self.my_role == "werewolf":
            return self._werewolf_vote()
        elif self.my_role == "seer":
            return self._seer_vote()
        else:
            return self._villager_vote()

    def _werewolf_vote(self) -> str:
        """Voting strategy for werewolves."""
        # 1. Avoid voting for other werewolves (if known)
        # 2. Vote for strong players who might figure us out
        # 3. Try to blend in with village voting patterns

        strong_players = self._identify_strong_players()
        threats = [p for p in strong_players if p != self.player_id]
        
        if threats:
            # Vote for the most credible threat
            return threats[0]
        
        # Fallback: vote with the majority
        return self._get_bandwagon_vote()

    def _seer_vote(self) -> str:
        """Voting strategy for seer."""
        # 1. Identify most likely werewolf based on trust scores
        # 2. Build consensus for vote
        # 3. Use suspicion flags to guide accusation

        suspected = self._rank_by_suspicion()
        
        if suspected:
            # Vote for highest suspicion, but only if score is high
            target, suspicion_score = suspected[0]
            if suspicion_score > 0.6:
                return target
        
        # Safety: vote for player with lowest trust
        lowest_trust = min(
            self.alive_players,
            key=lambda p: self.player_profiles[p].get("trust_score", 0.5),
            default=None
        )
        return lowest_trust or self._get_random_vote()

    def _villager_vote(self) -> str:
        """Voting strategy for regular villagers."""
        # 1. Trust the seer's guidance if identifiable
        # 2. Use suspicion analysis to identify werewolves
        # 3. Vote for consensus target when uncertain

        # Try to identify seer behavior (too confident, good reasoning)
        potential_seer = self._identify_potential_seer()
        
        if potential_seer:
            # Look for who the seer seems to suspect
            seer_profile = self.player_profiles.get(potential_seer)
            if seer_profile and seer_profile.get("accusations"):
                return seer_profile["accusations"][-1]
        
        # Fallback to suspicion ranking
        suspected = self._rank_by_suspicion()
        if suspected:
            return suspected[0][0]
        
        return self._get_random_vote()

    def _identify_potential_seer(self) -> Optional[str]:
        """Identify who might be the seer."""
        # Seers tend to:
        # - Have high confidence and accuracy in accusations
        # - Ask probing questions
        # - Build logical arguments

        candidates = []
        for player_id, profile in self.player_profiles.items():
            if player_id not in self.alive_players:
                continue
            
            confidence = profile.get("confidence_level", 0.5)
            consistency = profile.get("consistency_score", 1.0)
            reasoning_quality = len(profile.get("accusations", [])) > 0
            
            score = (confidence * 0.3) + (consistency * 0.4) + (1.0 if reasoning_quality else 0.0)
            if score > 0.7:
                candidates.append((player_id, score))
        
        return candidates[0][0] if candidates else None

    def _identify_strong_players(self) -> list:
        """Identify players who are good at analysis/persuasion."""
        candidates = []
        for player_id, profile in self.player_profiles.items():
            if player_id not in self.alive_players:
                continue
            
            strength = profile.get("confidence_level", 0.5) + profile.get("consistency_score", 1.0)
            if strength > 1.0:
                candidates.append((player_id, strength))
        
        candidates.sort(key=lambda x: x[1], reverse=True)
        return [p[0] for p in candidates[:3]]

    def _rank_by_suspicion(self) -> list:
        """Rank alive players by suspicion score."""
        rankings = []
        
        for player_id in self.alive_players:
            if player_id == self.player_id:
                continue
            
            profile = self.player_profiles.get(player_id, {})
            trust = profile.get("trust_score", 0.5)
            
            # Count suspicion flags
            flags = profile.get("suspicion_flags", [])
            suspicion = 1.0 - trust  # Inverse of trust
            
            for flag in flags:
                weight = self.SUSPICION_FLAGS.get(flag, 1.0)
                suspicion += weight * 0.1
            
            rankings.append((player_id, min(suspicion, 1.0)))
        
        rankings.sort(key=lambda x: x[1], reverse=True)
        return rankings

    def _get_bandwagon_vote(self) -> str:
        """Vote with the majority (blend in strategy)."""
        # Find the player receiving the most votes
        vote_counts = {}
        for votes in self.vote_history.values():
            if votes:
                target = votes[-1]
                vote_counts[target] = vote_counts.get(target, 0) + 1
        
        if vote_counts:
            bandwagon = max(vote_counts, key=vote_counts.get)
            return bandwagon
        
        return self._get_random_vote()

    def _get_random_vote(self) -> str:
        """Cast a random vote."""
        candidates = [p for p in self.alive_players if p != self.player_id]
        return random.choice(candidates) if candidates else self.player_id

    def on_player_eliminated(self, player_id: str, reason: str):
        """Track player elimination."""
        if player_id in self.alive_players:
            self.alive_players.discard(player_id)
            self.eliminated_players[player_id] = reason
            
            profile = self.player_profiles.get(player_id, {})
            logger.info(f"💀 {profile.get('name', 'Unknown')} eliminated: {reason}")
            
            # Update game state based on eliminated player
            self._update_game_analysis(player_id)

    def _update_game_analysis(self, eliminated_id: str):
        """Update analysis after player is eliminated."""
        profile = self.player_profiles.get(eliminated_id, {})
        
        # If a highly trusted player was a werewolf, recalibrate
        if self.eliminated_players.get(eliminated_id) == "werewolf":
            if profile.get("trust_score", 0.5) > 0.7:
                logger.info("⚠️  High-trust player was werewolf - recalibrating...")
                # Increase suspicion of similar players
                for player_id in self.alive_players:
                    if player_id == self.player_id:
                        continue
                    
                    other = self.player_profiles.get(player_id, {})
                    if abs(other.get("confidence_level", 0.5) - profile.get("confidence_level", 0.5)) < 0.2:
                        other["suspicion_flags"].append("similar_to_werewolf")
                        other["trust_score"] *= 0.9

    def on_game_end(self, result: dict):
        """Called when game ends."""
        logger.info(f"🏁 Game ended: {result}")
        self._reset_state()

    def _reset_state(self):
        """Reset state for new game."""
        self.initialize_game()

    def choose_action(self):
        """Main action selection (required by agent interface)."""
        # This will be called based on game phase
        if self.phase == "day":
            action = self.get_vote()
        elif self.phase == "night" and self.my_role == "werewolf":
            action = self._werewolf_night_action()
        elif self.phase == "night" and self.my_role == "seer":
            action = self._seer_night_action()
        else:
            action = "abstain"
        
        return action

    def _werewolf_night_action(self) -> str:
        """Choose night elimination target."""
        # Eliminate high-threat players
        candidates = self._identify_strong_players()
        return candidates[0] if candidates else self._get_random_vote()

    def _seer_night_action(self) -> str:
        """Choose player to investigate."""
        # Investigate most suspicious player
        suspected = self._rank_by_suspicion()
        return suspected[0][0] if suspected else self._get_random_vote()


def create_werewolf_agent_v2() -> WerewolfAgentV2:
    """Factory function to create a new Werewolf V2 agent."""
    return WerewolfAgentV2()


if __name__ == "__main__":
    # Test the agent
    agent = create_werewolf_agent_v2()
    agent.on_role_assigned("seer")
    
    print("✅ Werewolf Agent V2 initialized successfully")
    print(f"📋 Role strategies: {list(agent.ROLE_STRATEGIES.keys())}")
    print(f"📊 Communication weights: {agent.COMMUNICATION_WEIGHTS}")
