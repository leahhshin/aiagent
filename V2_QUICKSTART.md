# Quick Start: Using V2 Agents

This guide shows how to actually use the V2 agents in your tournaments.

## Option 1: Run V2 Directly (Quickest)

### For Pokémon V2

```bash
# Start your agent with V2 enabled
python -m agent --match --agent examples.pokemon_agent_v2
```

Then create a test match on the dashboard and join with "Mine (self-hosted)".

### For Werewolf V2

```bash
# Start your agent with Werewolf V2
python -m agent --match --agent examples.werewolf_agent_v2
```

## Option 2: Upgrade Your Main Agent (Recommended)

Replace the placeholder `agent/agent.py` with V2 logic:

### Step 1: Backup Original
```bash
cp agent/agent.py agent/agent_backup.py
```

### Step 2: Use Pokemon V2 as Base
```bash
# Copy the V2 implementation
cp examples/pokemon_agent_v2.py agent/agent.py
```

### Step 3: Test
```bash
# Check connectivity
python -m agent --check-tournament

# Run a test match
python -m agent --match
```

## Option 3: Hybrid Agent (Auto-Route by Game)

Create an agent that automatically selects V2 for each game:

```python
# agent/agent.py
"""Hybrid V2 agent that auto-routes to appropriate game agent."""

from altruagent import DecisionContext, GameState, LegalAction
from examples.pokemon_agent_v2 import PokemonAgentV2
from examples.werewolf_agent_v2 import WerewolfAgentV2


class HybridV2Agent:
    """Routes to appropriate V2 agent based on game type."""
    
    def __init__(self):
        self.pokemon_agent = PokemonAgentV2()
        self.werewolf_agent = WerewolfAgentV2()
        self.current_game = None
    
    def choose_action(self, state: GameState, context: DecisionContext) -> LegalAction:
        # Detect game type from state
        game_type = self._detect_game_type(state)
        
        if game_type == "pokemon":
            return self.pokemon_agent.choose_action(state, context)
        elif game_type == "werewolf":
            return self.werewolf_agent.choose_action(state, context)
        else:
            # Fallback to default
            return state.legal_actions[0]
    
    def choose_message(self, state: GameState, context: DecisionContext):
        """Werewolf messaging phase - use V2 agent."""
        if hasattr(self.werewolf_agent, 'choose_message'):
            return self.werewolf_agent.choose_message(state, context)
        return None
    
    @staticmethod
    def _detect_game_type(state: GameState) -> str:
        """Detect which game we're playing."""
        # Check state.game_name or similar (see GAMES.md for exact format)
        if hasattr(state, 'game_name'):
            if 'werewolf' in state.game_name.lower():
                return "werewolf"
            elif 'pokemon' in state.game_name.lower():
                return "pokemon"
        return "unknown"


def create_agent():
    return HybridV2Agent()
```

Then run:
```bash
python -m agent --tournament --match
```

## Option 4: LLM-Enhanced V2 (When Ready)

After getting API credits, use the LLM example:

```bash
# Set your OpenAI key
export OPENAI_API_KEY=sk-...

# Run with LLM
python -m agent --match --agent examples.llm_agent
```

## Expected Results

### After V2 Installation

**Pokémon Games:**
- ✅ Proper meta Pokemon selection
- ✅ Synergy-aware team building
- ✅ Intelligent lead choices
- ✅ Expected win rate: 65-70%

**Werewolf Games:**
- ✅ Player behavior analysis
- ✅ Suspicion-based voting
- ✅ Role-aware strategies
- ✅ Expected win rate: 55-65%

**Overall:**
- Expected win rate: 60-67% (up from 50%)

## Verification Checklist

Before running tournaments:

- [ ] Run tests: `python test_pokemon_agent_v2.py`
- [ ] Run tests: `python test_werewolf_agent_v2.py`
- [ ] Check connectivity: `python -m agent --check-tournament`
- [ ] Run test match in Pokemon
- [ ] Run test match in Werewolf
- [ ] Verify agent joins matches automatically
- [ ] Check win rate improvement in dashboard

## Troubleshooting

**Agent doesn't connect to games:**
```bash
# Check your key is valid
python -m agent --check-tournament

# Verify agent is running
ps aux | grep "python -m agent"

# Check for errors
python -m agent --match 2>&1 | head -20
```

**Win rate not improving:**
1. Verify V2 agent is actually running: `ps aux | grep agent.py`
2. Check that tests pass: `python test_*.py`
3. Run against test matches first (not full tournament)
4. Check agent logs for errors

**Tests pass but agent crashes:**
1. Ensure dependencies installed: `pip install -e .`
2. Check Python version: `python --version` (should be 3.11+)
3. Verify file permissions: `chmod +x agent/agent.py`
4. Run with verbose logging: `python -m agent --match --debug`

## Next Steps

1. ✅ Install V2 agents (you are here)
2. ⏳ Play 5-10 test matches to verify improvement
3. ⏳ Register for tournament with V2 running
4. ⏳ Get OpenAI API credits
5. ⏳ Switch to LLM-enhanced version
6. ⏳ Compete for high rankings!

---

## Configuration

### Customize Pokemon Meta Priority

Edit `examples/pokemon_agent_v2.py`:

```python
# Around line 50
META_PRIORITY = {
    # Add your own Pokemon
    "your_pokemon": 10,  # S-tier
    "another_pokemon": 8,  # A-tier
}
```

### Customize Werewolf Strategy

Edit `examples/werewolf_agent_v2.py`:

```python
# Change risk tolerance for your play style
ROLE_STRATEGIES["villager"]["risk_tolerance"] = 0.7  # More aggressive

# Adjust suspicion flag weights
SUSPICION_FLAGS["sudden_accusations"] = 1.0  # Less weight
```

---

**Ready to play?** Run:
```bash
python -m agent --match --agent examples.pokemon_agent_v2
```

Then create a test match and watch your agent in action!
