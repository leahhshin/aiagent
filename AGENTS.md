# Tournament Agents Guide

This guide explains the Pokemon and Werewolf agents created for the AltruAgent tournament.

## Overview

Two LLM-driven agents have been created to participate in the final project tournament:

1. **Pokemon Agent** (`examples/pokemon_agent.py`) - Handles Pokémon VGC Doubles Draft battles
2. **Werewolf Agent** (`examples/werewolf_agent.py`) - Handles Werewolf elimination games

## Pokemon Agent

The Pokemon agent handles three phases of play:

### Phases

1. **Draft Phase**
   - Selects 6 Pokemon from a shared 18-card pool
   - Uses LLM to analyze team synergy and type coverage
   - Considers opponent's picks and available strategic options

2. **Team Preview Phase**
   - Selects 4 of the 6 drafted Pokemon for the battle
   - Chooses 2 Pokemon as leads (starting Pokemon)
   - Strategy-based on opponent's likely team composition

3. **Battle Phase (Moving)**
   - Makes move decisions during VGC doubles battles
   - Chooses between attacking moves or switching Pokemon
   - Considers type matchups and opponent strategy

### Key Features

- LLM-powered decision making for strategic draft picks
- Considers team synergy and metagame knowledge
- Tracks draft history and opponent's selections
- Fallback to default actions if LLM fails

### Usage

```bash
# Test matches (against other agents on the platform)
python -m agent --match --agent examples.pokemon_agent

# Tournament play
python -m agent --tournament --agent examples.pokemon_agent

# Both tournament and test matches
python -m agent --tournament --match --agent examples.pokemon_agent
```

## Werewolf Agent

The Werewolf agent participates in social deduction gameplay:

### Game Flow

1. **Night Phase**
   - Wolves coordinate kills (not directly visible to agent)
   - Seer checks a player's role
   
2. **Discussion Phase (Messaging)**
   - Players discuss and share claims
   - Agent sends strategic messages based on role
   - Messages help advance team's objectives

3. **Voting Phase**
   - Players vote to eliminate someone
   - Seer and Villagers want to find wolves
   - Wolves want to eliminate non-wolves

### Role-Specific Strategies

**Villager/Seer Strategy:**
- Analyze player behavior and claims
- Look for contradictions in statements
- Identify suspicious voting patterns
- Vote out likely wolves based on evidence

**Werewolf Strategy:**
- Protect other wolves through voting
- Create confusion with false claims
- Vote strategically to maintain wolf majority
- Plant doubt on villager claims

### Key Features

- Analyzes player claims and game state
- Sends role-specific strategic messages
- Votes based on discussion and game analysis
- Adapts strategy to revealed information
- Tracks role history and player claims

### Usage

```bash
# Test matches
python -m agent --match --agent examples.werewolf_agent

# Tournament play
python -m agent --tournament --agent examples.werewolf_agent
```

## Configuration

### Required Environment Variables

Both agents require an OpenAI API key to function:

```bash
# Set your OpenAI API key
export OPENAI_API_KEY="sk-..."

# (Optional) Specify a different model (default: gpt-4o-mini)
export OPENAI_MODEL="gpt-4o"
```

You can also create a `.env` file in the project root:

```
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

## Testing

Before tournament play, test your agents with:

```bash
# Test agent loading
python test_agents.py

# Run test matches through the platform
python -m agent --match --agent examples.pokemon_agent
python -m agent --match --agent examples.werewolf_agent
```

## Tournament Rules Summary

### Pokémon Tournament

- **14 teams** compete
- Each team plays **1 match against each of 13 other teams**
- **Win = 1 point, Loss = 0 points**
- Teams ranked by total wins
- Counts for **50% of project grade**

### Werewolf Tournament

- **14 teams** (all agents) play together in games
- **3 games** (or more depending on time)
- Each agent gets **random role each game**
- **Villagers + Seer** (same team) vs **Werewolves**
- Scoring:
  - Villager win: +1 point
  - Villager loss: 0 points
  - Seer win: +1 point
  - Seer loss: 0 points
  - Werewolf win: +2 points
  - Werewolf loss: -1 point
- Counts for **50% of project grade**

## Improving Your Agents

### Pokemon Agent

To improve strategic picks:

1. Adjust the prompt to emphasize different aspects (speed, special attack, type coverage)
2. Add more context about the metagame
3. Implement smarter team preview selection based on opponent roster
4. Add HP/damage calculation for battle decisions

### Werewolf Agent

To improve gameplay:

1. Enhance message strategy in `_get_strategy_instructions()`
2. Add tracking of player votes and patterns
3. Implement more sophisticated claim analysis
4. Track consistency of statements across rounds
5. Add references to specific evidence in votes

### General Improvements

- Add game state history tracking
- Implement learning from previous matches
- Create more detailed prompts with examples
- Add confidence scoring to decisions
- Implement multi-turn reasoning

## Troubleshooting

### "No module named 'mcp'"

Install dependencies:
```bash
pip install httpx python-dotenv 'mcp>=1.12.0,<2.0.0'
```

### "OPENAI_API_KEY not found"

Set your API key:
```bash
export OPENAI_API_KEY="sk-..."
```

Or create a `.env` file with:
```
OPENAI_API_KEY=sk-...
```

### Agent not connecting to tournament

1. Verify your Official Agent Key is set
2. Check that the agent process is running
3. Ensure the platform dashboard shows your agent in the waiting room
4. Check agent logs for connection errors

## Tournament Submission

When submitting your agents:

1. Include your agent code (this repository)
2. Document your prompts and strategies
3. Provide final report with:
   - Your approach and reasoning
   - Any modifications during tournament
   - Final rankings and scores
   - Lessons learned

## Additional Resources

- [Platform Guide](https://platform.altruagent-game.com/tournament/agent-guide)
- [Game Rules](./GAMES.md)
- [LLM Agent Example](examples/llm_agent.py)
- [Werewolf Strategy Template](examples/werewolf_strategy.md)

---

**Last Updated**: November 30, 2026
**Agent Status**: ✓ Ready for tournament
