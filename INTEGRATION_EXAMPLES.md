"""
Example: How to integrate V2 into your main agent.

This file shows 3 ways to use V2:
1. Direct usage (simplest)
2. Integration into existing agent (recommended)
3. Hybrid routing by game type (most flexible)

Pick the option that works best for your setup.
"""

# OPTION 1: Direct Usage (Simplest)
# ===================================
# Just run your V2 agent directly:
#
#   python -m agent --match --agent examples.pokemon_agent_v2
#   python -m agent --tournament --agent examples.werewolf_agent_v2
#
# No code changes needed!


# OPTION 2: Import V2 into Your Main Agent (Recommended)
# =======================================================

from altruagent import DecisionContext, GameState, LegalAction
from examples.pokemon_agent_v2 import PokemonAgentV2


class MainAgentWithV2:
    """Main agent that uses V2 internally."""
    
    def __init__(self):
        # Initialize V2 agents
        self.pokemon_v2 = PokemonAgentV2()
        self.game_active = None
    
    def choose_action(self, state: GameState, context: DecisionContext) -> LegalAction:
        """
        Main decision point. Delegates to V2 when appropriate.
        """
        # Detect which game we're playing
        game_type = self._detect_game(state)
        
        if game_type == "pokemon":
            # Use V2 for Pokemon
            return self.pokemon_v2.choose_action(state, context)
        elif game_type == "werewolf":
            # For Werewolf, use a placeholder (or implement separately)
            # This would use werewolf_agent_v2 similarly
            return state.legal_actions[0]
        else:
            # Fallback for unknown games
            return state.legal_actions[0]
    
    @staticmethod
    def _detect_game(state: GameState) -> str:
        """Detect which game we're in."""
        # Look for game-specific indicators in state
        # See GAMES.md for exact fields
        if hasattr(state, 'game_name'):
            if 'pokemon' in state.game_name.lower():
                return "pokemon"
            elif 'werewolf' in state.game_name.lower():
                return "werewolf"
        return "unknown"


def create_agent():
    """Required by AltruAgent framework."""
    return MainAgentWithV2()


# OPTION 3: Hybrid Routing by Game (Most Flexible)
# ==================================================

from examples.pokemon_agent_v2 import PokemonAgentV2
from examples.werewolf_agent_v2 import WerewolfAgentV2


class HybridV2Agent:
    """
    Routes to appropriate V2 agent based on game type.
    
    Use this if you want:
    - Pokémon to use V2 Pokemon agent
    - Werewolf to use V2 Werewolf agent
    - Other games to use default
    """
    
    def __init__(self):
        self.pokemon_agent = PokemonAgentV2()
        self.werewolf_agent = WerewolfAgentV2()
        self.current_game = None
    
    def choose_action(self, state: GameState, context: DecisionContext) -> LegalAction:
        """Route to correct V2 agent."""
        game_type = self._detect_game_type(state)
        
        if game_type == "pokemon":
            return self.pokemon_agent.choose_action(state, context)
        elif game_type == "werewolf":
            return self.werewolf_agent.choose_action(state, context)
        else:
            return state.legal_actions[0]
    
    def choose_message(self, state: GameState, context: DecisionContext):
        """Route Werewolf messaging to V2."""
        # Werewolf can have a messaging phase before voting
        if hasattr(self.werewolf_agent, 'choose_message'):
            return self.werewolf_agent.choose_message(state, context)
        return None
    
    @staticmethod
    def _detect_game_type(state: GameState) -> str:
        """Detect which game we're playing."""
        if hasattr(state, 'game_name'):
            name = state.game_name.lower()
            if 'pokemon' in name or 'pkmn' in name:
                return "pokemon"
            elif 'werewolf' in name or 'mafia' in name:
                return "werewolf"
        return "unknown"


def create_agent():
    """Required by AltruAgent framework."""
    return HybridV2Agent()


# OPTION 4: Custom Integration Example
# ======================================

class CustomV2Integration:
    """
    Example showing how to build custom logic on top of V2.
    
    Use this pattern if you want to:
    - Add pre/post-processing
    - Log decisions
    - Experiment with modifications
    - Blend multiple strategies
    """
    
    def __init__(self):
        self.pokemon_v2 = PokemonAgentV2()
        self.decision_log = []
    
    def choose_action(self, state: GameState, context: DecisionContext) -> LegalAction:
        """Custom logic using V2 as base."""
        
        # PRE-PROCESSING: Analyze the situation
        analysis = self._analyze_state(state)
        
        # CORE: Get V2 recommendation
        v2_action = self.pokemon_v2.choose_action(state, context)
        
        # POST-PROCESSING: Enhance or modify
        final_action = self._post_process(v2_action, analysis)
        
        # LOGGING: Track decisions
        self.decision_log.append({
            "action": final_action,
            "analysis": analysis,
            "v2_recommendation": v2_action,
        })
        
        return final_action
    
    def _analyze_state(self, state: GameState) -> dict:
        """Pre-analyze the game state."""
        return {
            "turn": getattr(state, 'turn', 0),
            "phase": getattr(state, 'phase', 'unknown'),
            "action_count": len(state.legal_actions),
        }
    
    def _post_process(self, action: LegalAction, analysis: dict) -> LegalAction:
        """Post-process the action if needed."""
        # Example: Override if only 1 action available
        if analysis["action_count"] == 1:
            # Return the forced action
            # (normally V2 would already handle this)
            pass
        
        return action


# TESTING: How to Use These Options
# ==================================

if __name__ == "__main__":
    print("V2 Integration Options")
    print("=" * 50)
    print()
    print("OPTION 1: Direct Usage")
    print("  python -m agent --match --agent examples.pokemon_agent_v2")
    print()
    print("OPTION 2: Import into Main Agent")
    print("  Edit agent/agent.py to use MainAgentWithV2")
    print("  python -m agent --match")
    print()
    print("OPTION 3: Hybrid Routing")
    print("  Edit agent/agent.py to use HybridV2Agent")
    print("  python -m agent --match")
    print()
    print("OPTION 4: Custom Integration")
    print("  Edit agent/agent.py to use CustomV2Integration")
    print("  python -m agent --match")
    print()
    print("=" * 50)
    print("RECOMMENDATION: Start with Option 1 or 2")
    print("Option 1 = Quickest start")
    print("Option 2 = Cleanest integration")
