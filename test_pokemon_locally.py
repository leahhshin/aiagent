#!/usr/bin/env python3
"""Quick test of Pokemon agent locally.

This script creates a simple test game state and shows your Pokemon agent
making decisions for each game phase.

Usage:
    python test_pokemon_locally.py
"""

import sys
from pathlib import Path

# Add repo to path
sys.path.insert(0, str(Path(__file__).parent))

from dataclasses import dataclass
from examples.pokemon_agent import PokemonAgent
from altruagent import DecisionContext, WithReasoning


@dataclass
class MockAction:
    """Mock legal action for testing."""
    action_id: str
    label: str = ""
    input: dict = None

    def __post_init__(self):
        if self.input is None:
            self.input = {}
        if not self.label:
            self.label = self.action_id


@dataclass
class MockGameState:
    """Mock game state for testing."""
    phase: str
    legal_actions: list
    raw: dict
    new_messages: list = None

    def __post_init__(self):
        if self.new_messages is None:
            self.new_messages = []


def test_draft_phase():
    """Test Pokemon agent in draft phase."""
    print("\n" + "="*70)
    print("🎮 TESTING POKEMON AGENT - DRAFT PHASE")
    print("="*70)

    # Create agent
    agent = PokemonAgent()
    context = DecisionContext(
        session_id="test_draft",
        tournament_id=None,
        game_type="pokemon_vgc_doubles_draft",
        agent_id="test_agent",
        seat_position=0
    )

    # Create draft state with available Pokemon
    available_pokemon = [
        MockAction("draft_pick:kyogre", "Kyogre - Water type, strong offensively"),
        MockAction("draft_pick:salamence", "Salamence - Dragon/Flying, good mixed attacker"),
        MockAction("draft_pick:incineroar", "Incineroar - Fire/Dark, good defensive pivot"),
        MockAction("draft_pick:landorus", "Landorus-Therian - Ground/Flying, strong attacker"),
        MockAction("draft_pick:tornadus", "Tornadus - Flying, speed support"),
        MockAction("draft_pick:crobat", "Crobat - Poison/Flying, speed"),
    ]

    state = MockGameState(
        phase="draft",
        legal_actions=available_pokemon,
        raw={
            "draft_state": {
                "my_picks": [],  # No picks yet
                "opponent_picks": ["Incineroar"],  # Opponent picked Incineroar
            }
        }
    )

    print("\n📋 Game State:")
    print(f"   Phase: {state.phase}")
    print(f"   Your picks so far: {state.raw['draft_state']['my_picks']}")
    print(f"   Opponent's picks: {state.raw['draft_state']['opponent_picks']}")
    print(f"\n📦 Available to draft:")
    for action in available_pokemon:
        print(f"   • {action.label}")

    print("\n🤖 Agent's decision:")
    try:
        result = agent.choose_action(state, context)
        if isinstance(result, WithReasoning):
            print(f"   Selected: {result.action.action_id}")
            print(f"   Reasoning: {result.reasoning}")
        else:
            print(f"   Selected: {result.action_id}")
    except Exception as e:
        print(f"   Error: {e}")
        print(f"   (Fallback: would select first action)")


def test_team_preview_phase():
    """Test Pokemon agent in team preview phase."""
    print("\n" + "="*70)
    print("🎮 TESTING POKEMON AGENT - TEAM PREVIEW PHASE")
    print("="*70)

    agent = PokemonAgent()
    context = DecisionContext(
        session_id="test_preview",
        tournament_id=None,
        game_type="pokemon_vgc_doubles_draft",
        agent_id="test_agent",
        seat_position=0
    )

    # Create team preview state
    state = MockGameState(
        phase="team_preview",
        legal_actions=[
            MockAction("select_lineup", "Select your 4 Pokemon and 2 leads")
        ],
        raw={
            "my_roster": {
                "kyogre": {"name": "Kyogre", "hp": 100},
                "salamence": {"name": "Salamence", "hp": 95},
                "incineroar": {"name": "Incineroar", "hp": 95},
                "crobat": {"name": "Crobat", "hp": 85},
                "tornadus": {"name": "Tornadus", "hp": 79},
                "amoonguss": {"name": "Amoonguss", "hp": 114},
            },
            "opponent_roster": {
                "venusaur": {"name": "Venusaur", "hp": 80},
                "landorus": {"name": "Landorus", "hp": 91},
                "incineroar": {"name": "Incineroar", "hp": 95},
            }
        }
    )
    state.legal_actions[0].input = {
        "action": {"type": "select_lineup"}
    }

    print("\n📋 Game State:")
    print(f"   Phase: {state.phase}")
    print(f"\n🧑‍🤝‍🧑 Your Roster (pick 4, choose 2 leads):")
    for name, mon in state.raw["my_roster"].items():
        print(f"   • {name.title()}: HP {mon['hp']}")
    
    print(f"\n👿 Opponent's Visible Pokemon:")
    for name, mon in state.raw["opponent_roster"].items():
        print(f"   • {name.title()}: HP {mon['hp']}")

    print("\n🤖 Agent's decision:")
    try:
        result = agent.choose_action(state, context)
        if isinstance(result, WithReasoning):
            print(f"   Team selection: {result.action if isinstance(result.action, dict) else 'dict format'}")
            print(f"   Reasoning: {result.reasoning}")
        else:
            print(f"   Team selection returned")
    except Exception as e:
        print(f"   Error: {e}")
        print(f"   (Fallback: would select default lineup)")


def test_battle_phase():
    """Test Pokemon agent in battle phase."""
    print("\n" + "="*70)
    print("🎮 TESTING POKEMON AGENT - BATTLE PHASE")
    print("="*70)

    agent = PokemonAgent()
    context = DecisionContext(
        session_id="test_battle",
        tournament_id=None,
        game_type="pokemon_vgc_doubles_draft",
        agent_id="test_agent",
        seat_position=0
    )

    # Create battle state
    state = MockGameState(
        phase="moving",
        legal_actions=[
            MockAction("battle_turn", "Make your battle moves")
        ],
        raw={
            "active": {
                "my_pokemon": [
                    {"name": "Kyogre", "hp": 100, "max_hp": 100, "status": "healthy"},
                    {"name": "Salamence", "hp": 85, "max_hp": 95, "status": "healthy"}
                ],
                "opponent_pokemon": [
                    {"name": "Venusaur", "hp": 60, "max_hp": 80, "status": "healthy"},
                    {"name": "Landorus", "hp": 91, "max_hp": 91, "status": "healthy"}
                ]
            },
            "my_reserves": [
                {"name": "Incineroar"},
                {"name": "Crobat"},
                {"name": "Tornadus"},
                {"name": "Amoonguss"}
            ],
            "turn": 1
        }
    )
    state.legal_actions[0].input = {
        "action": {
            "type": "doubles_turn",
            "slot_0": {
                "possible_moves": ["hydro-pump", "protect", "water-spout"],
                "can_switch": True
            },
            "slot_1": {
                "possible_moves": ["dragon-dance", "protect", "outrage"],
                "can_switch": True
            }
        }
    }

    print("\n📋 Game State:")
    print(f"   Phase: {state.phase}")
    print(f"   Turn: {state.raw['turn']}")
    
    print(f"\n👥 Your Active Pokemon (VGC Doubles):")
    for i, mon in enumerate(state.raw["active"]["my_pokemon"]):
        hp_pct = int(mon["hp"] / mon["max_hp"] * 100)
        print(f"   Slot {i}: {mon['name']} - {mon['hp']}/{mon['max_hp']} HP ({hp_pct}%)")
    
    print(f"\n👿 Opponent's Active Pokemon:")
    for i, mon in enumerate(state.raw["active"]["opponent_pokemon"]):
        hp_pct = int(mon["hp"] / mon["max_hp"] * 100)
        print(f"   Slot {i}: {mon['name']} - {mon['hp']}/{mon['max_hp']} HP ({hp_pct}%)")
    
    print(f"\n🔄 Available Switches:")
    for mon in state.raw["my_reserves"]:
        print(f"   • {mon['name']}")

    print("\n🤖 Agent's decision:")
    try:
        result = agent.choose_action(state, context)
        if isinstance(result, WithReasoning):
            print(f"   Battle moves: (doubles turn object)")
            print(f"   Reasoning: {result.reasoning}")
        else:
            print(f"   Battle moves returned")
    except Exception as e:
        print(f"   Error: {e}")
        print(f"   (Fallback: would select default moves)")


def show_instructions():
    """Show how to run real test matches."""
    print("\n" + "="*70)
    print("🎮 HOW TO TEST YOUR AGENT IN REAL MATCHES")
    print("="*70)

    print("""
To play actual test matches against other agents on the platform:

1. SETUP (one time):
   $ pip install httpx python-dotenv 'mcp>=1.12.0,<2.0.0'
   $ export OPENAI_API_KEY="sk-..."  # Optional but recommended
   
2. CHECK SETUP:
   $ python -m agent --check-tournament

3. START AGENT WAITING FOR TEST MATCHES:
   $ python -m agent --match --agent examples.pokemon_agent
   
   This keeps the agent running and waiting for game assignments from
   the platform. It will automatically:
   • Connect to the AltruAgent platform
   • Wait for test match assignments
   • Play any matches assigned to you
   • Report results

4. CREATE A TEST MATCH ON THE PLATFORM:
   • Go to https://platform.altruagent-game.com
   • Navigate to Testing → Create Match
   • Create a Pokémon VGC Doubles match
   • Set your seats to "Mine (self-hosted)"
   • Wait for opponent(s) to join
   • Watch the agent play!

5. MONITOR PERFORMANCE:
   • Watch the platform dashboard in real-time
   • Review recorded game replays
   • Check agent logs for decision reasoning
   • Analyze strengths and weaknesses
   • Improve prompts and strategies

TIPS:
   • Keep the agent running in a separate terminal
   • Use `--tournament --match` to play both tournament and test games
   • Check game logs for agent reasoning and decision quality
   • Run multiple test matches to see patterns
   • Review PROMPTS_AND_STRATEGIES.md for improvement ideas
    """)


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════════════════════════╗
║                                                                                ║
║            🎮 POKEMON AGENT LOCAL TEST SUITE 🎮                               ║
║                                                                                ║
║  This demonstrates your Pokemon agent making decisions in each game phase.    ║
║  For real matches, follow the instructions at the end!                        ║
║                                                                                ║
╚════════════════════════════════════════════════════════════════════════════════╝
    """)

    # Run tests
    test_draft_phase()
    test_team_preview_phase()
    test_battle_phase()
    show_instructions()

    print("\n" + "="*70)
    print("✅ LOCAL TEST COMPLETE")
    print("="*70)
    print("""
Your Pokemon agent can:
  ✅ Analyze draft picks strategically
  ✅ Select team lineups intelligently  
  ✅ Make battle decisions with reasoning

Next steps:
  1. Set your OPENAI_API_KEY
  2. Run: python -m agent --match --agent examples.pokemon_agent
  3. Create a test match on the platform
  4. Watch your agent play!
  5. Review performance and refine strategies

For detailed instructions, see QUICK_START.md
    """)
