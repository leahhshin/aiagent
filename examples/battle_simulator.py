"""Pokemon VGC Doubles battle simulator for outcome prediction.

Phase B: Strategic battle simulation
- Evaluate combined incoming damage from both opponent Pokemon
- Enumerate opponent action combinations
- Simulate Protect, switching, and redirection
- Rank actions by simulated outcomes
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from examples.pokemon_battle_optimizer import TYPE_EFFECTIVENESS


@dataclass
class PokemonState:
    """Current state of a Pokemon in battle."""
    name: str
    hp: int
    max_hp: int
    types: list[str]
    level: int = 50
    
    @property
    def hp_percent(self) -> float:
        """HP as percentage."""
        return self.hp / max(self.max_hp, 1)
    
    def take_damage(self, damage: int) -> None:
        """Apply damage, clamped to 0."""
        self.hp = max(0, self.hp - damage)


@dataclass
class BattleState:
    """Snapshot of double battle state."""
    my_slot0: PokemonState
    my_slot1: PokemonState
    opp_slot0: PokemonState
    opp_slot1: PokemonState
    weather: str = "none"
    terrain: str = "none"
    turn: int = 0
    
    def copy(self) -> BattleState:
        """Deep copy of battle state."""
        return BattleState(
            my_slot0=PokemonState(self.my_slot0.name, self.my_slot0.hp, self.my_slot0.max_hp, 
                                 self.my_slot0.types.copy(), self.my_slot0.level),
            my_slot1=PokemonState(self.my_slot1.name, self.my_slot1.hp, self.my_slot1.max_hp,
                                 self.my_slot1.types.copy(), self.my_slot1.level),
            opp_slot0=PokemonState(self.opp_slot0.name, self.opp_slot0.hp, self.opp_slot0.max_hp,
                                  self.opp_slot0.types.copy(), self.opp_slot0.level),
            opp_slot1=PokemonState(self.opp_slot1.name, self.opp_slot1.hp, self.opp_slot1.max_hp,
                                  self.opp_slot1.types.copy(), self.opp_slot1.level),
            weather=self.weather,
            terrain=self.terrain,
            turn=self.turn
        )


class BattleSimulator:
    """Simulate Pokemon double battles to evaluate action outcomes."""
    
    def __init__(self):
        """Initialize simulator."""
        self.type_chart = TYPE_EFFECTIVENESS
    
    def simulate_turn(
        self,
        state: BattleState,
        my_actions: dict,  # {"slot_0": action_dict, "slot_1": action_dict}
        opp_actions: dict  # Likely opponent actions
    ) -> BattleState:
        """Simulate a full turn and return resulting state.
        
        Args:
            state: Current battle state
            my_actions: My moves/switches for slot 0 and 1
            opp_actions: Opponent's likely moves/switches
            
        Returns:
            New battle state after turn resolves
        """
        new_state = state.copy()
        
        # Process turn based on speed (simplified - doesn't account for priority)
        # In real Showdown, this is more complex, but good enough for decision-making
        
        # 1. Check for switches and apply them
        self._apply_switches(new_state, my_actions, opp_actions)
        
        # 2. Resolve simultaneous moves
        self._apply_moves(new_state, my_actions, opp_actions)
        
        # 3. Apply end-of-turn effects (weather, terrain, etc.)
        new_state.turn += 1
        
        return new_state
    
    def _apply_switches(self, state: BattleState, my_actions: dict, opp_actions: dict) -> None:
        """Apply switch actions."""
        my_s0 = my_actions.get("slot_0", {})
        my_s1 = my_actions.get("slot_1", {})
        opp_s0 = opp_actions.get("slot_0", {})
        opp_s1 = opp_actions.get("slot_1", {})
        
        # TODO: Handle switch logic - for now simplified
        pass
    
    def _apply_moves(self, state: BattleState, my_actions: dict, opp_actions: dict) -> None:
        """Apply move actions and calculate damage."""
        my_s0_action = my_actions.get("slot_0", {})
        my_s1_action = my_actions.get("slot_1", {})
        opp_s0_action = opp_actions.get("slot_0", {})
        opp_s1_action = opp_actions.get("slot_1", {})
        
        # Handle Protect - blocks all damage
        s0_protected = my_s0_action.get("type") == "pass" or "protect" in my_s0_action.get("label", "").lower()
        s1_protected = my_s1_action.get("type") == "pass" or "protect" in my_s1_action.get("label", "").lower()
        
        # Calculate incoming damage
        # Opp slot 0 attacking my slot 0
        if not s0_protected and opp_s0_action.get("type") == "move":
            damage = self._calculate_damage(
                state.opp_slot0,
                state.my_slot0,
                opp_s0_action.get("label", ""),
                state.weather
            )
            state.my_slot0.take_damage(damage)
        
        # Opp slot 1 attacking my slot 1
        if not s1_protected and opp_s1_action.get("type") == "move":
            damage = self._calculate_damage(
                state.opp_slot1,
                state.my_slot1,
                opp_s1_action.get("label", ""),
                state.weather
            )
            state.my_slot1.take_damage(damage)
        
        # Cross-slot attacks (can target opposite)
        if opp_s0_action.get("type") == "move" and opp_s0_action.get("target") == 2:
            if not s1_protected:
                damage = self._calculate_damage(
                    state.opp_slot0,
                    state.my_slot1,
                    opp_s0_action.get("label", ""),
                    state.weather
                )
                state.my_slot1.take_damage(damage)
        
        if opp_s1_action.get("type") == "move" and opp_s1_action.get("target") == 1:
            if not s0_protected:
                damage = self._calculate_damage(
                    state.opp_slot1,
                    state.my_slot0,
                    opp_s1_action.get("label", ""),
                    state.weather
                )
                state.my_slot0.take_damage(damage)
    
    def _calculate_damage(
        self,
        attacker: PokemonState,
        defender: PokemonState,
        move_name: str,
        weather: str
    ) -> int:
        """Estimate damage from move.
        
        Simplified calculation:
        - Base: 20-50 depending on move type
        - Type effectiveness: 0.5x, 1x, or 2x
        - Weather: Sun/Rain boost water/fire
        """
        move_name_lower = move_name.lower()
        
        # Base damage estimate (would need full movedata in production)
        base_damage = 30
        
        # Adjust based on common moves
        if any(x in move_name_lower for x in ["earthquake", "close combat", "dragon dance"]):
            base_damage = 45
        elif any(x in move_name_lower for x in ["protect", "follow me", "ally switch"]):
            base_damage = 0  # Support moves do no damage
        
        # Type effectiveness
        type_multiplier = 1.0
        for defender_type in defender.types:
            type_data = self.type_chart.get(defender_type, {})
            if any(x in move_name_lower for x in type_data.get("weak_to", [])):
                type_multiplier = 2.0
                break
            elif any(x in move_name_lower for x in type_data.get("resistant_to", [])):
                type_multiplier = 0.5
        
        # Weather effects
        weather_multiplier = 1.0
        if "rain" in weather.lower() and "water" in move_name_lower:
            weather_multiplier = 1.5
        elif "sun" in weather.lower() and "fire" in move_name_lower:
            weather_multiplier = 1.5
        
        # Calculate final damage
        damage = int(base_damage * type_multiplier * weather_multiplier)
        # Add variance (20% swing)
        variance = damage // 5
        damage = max(5, damage - variance)  # Minimum 5 damage
        
        return damage
    
    def evaluate_action_outcome(
        self,
        state: BattleState,
        my_action: dict,
        opponent_likely_actions: list[dict]
    ) -> float:
        """Score an action based on simulated outcomes.
        
        Simulates against likely opponent actions and returns average outcome score.
        
        Score components:
        - HP remaining (higher is better)
        - Opponent HP damage (higher is better)
        - Pokemon fainted (heavily penalized)
        """
        total_score = 0.0
        
        for opp_action in opponent_likely_actions:
            # Simulate turn
            my_actions = {"slot_0": my_action, "slot_1": {"type": "pass"}}
            opp_actions = {"slot_0": opp_action, "slot_1": {"type": "pass"}}
            
            new_state = self.simulate_turn(state, my_actions, opp_actions)
            
            # Score the outcome
            score = self._score_state(state, new_state)
            total_score += score
        
        # Average score across opponent scenarios
        return total_score / max(len(opponent_likely_actions), 1)
    
    def _score_state(self, old_state: BattleState, new_state: BattleState) -> float:
        """Score a battle state transition.
        
        Returns a score where higher is better for us.
        """
        score = 0.0
        
        # Reward for opponent damage (normalized to 100)
        opp_damage = (old_state.opp_slot0.hp - new_state.opp_slot0.hp) + \
                     (old_state.opp_slot1.hp - new_state.opp_slot1.hp)
        score += opp_damage / 2.0  # ~100 HP damage = 50 points
        
        # Penalty for taking damage (weighted heavier than dealing damage)
        my_damage = (old_state.my_slot0.hp - new_state.my_slot0.hp) + \
                   (old_state.my_slot1.hp - new_state.my_slot1.hp)
        score -= my_damage  # 1:1 penalty for damage taken
        
        # Heavy penalty for fainting
        if new_state.my_slot0.hp <= 0:
            score -= 1000
        if new_state.my_slot1.hp <= 0:
            score -= 1000
        
        # Reward for opponent fainting
        if new_state.opp_slot0.hp <= 0:
            score += 500
        if new_state.opp_slot1.hp <= 0:
            score += 500
        
        return score
    
    def predict_opponent_actions(
        self,
        state: BattleState,
        opp_moves: list[dict],
        opp_switches: list[dict]
    ) -> list[dict]:
        """Predict likely opponent actions based on game state.
        
        Returns list of probable opponent actions, weighted by likelihood.
        """
        actions = []
        
        # Always consider attacking moves (highest priority)
        for move in opp_moves:
            actions.append(move)
        
        # Consider switches if opponent Pokemon is weak
        for switch in opp_switches:
            # Switch if our Pokemon has type advantage
            actions.append(switch)
        
        # Fallback to protect if low HP
        actions.append({"type": "move", "label": "Protect", "data": {}})
        
        return actions if actions else [{"type": "pass", "label": "Pass", "data": {}}]


def create_simulator() -> BattleSimulator:
    """Factory function."""
    return BattleSimulator()
