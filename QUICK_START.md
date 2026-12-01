# Quick Start: Running Your Tournament Agents

## 🚀 Setup (5 minutes)

### 1. Install Dependencies
```bash
pip install httpx python-dotenv 'mcp>=1.12.0,<2.0.0'
```

### 2. Set Your OpenAI API Key
```bash
export OPENAI_API_KEY="sk-your-key-here"
```

Or create a `.env` file:
```
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
```

## ✅ Testing (2 minutes)

Verify agents load correctly:
```bash
python test_agents.py
python validate_agents.py
```

Expected output:
```
✓ PASS: pokemon_agent
✓ PASS: werewolf_agent
```

## 🎮 Test Matches (Before Tournament)

Play test matches on the platform:
```bash
# In one terminal, run Pokemon agent
python -m agent --match --agent examples.pokemon_agent

# In another terminal, run Werewolf agent
python -m agent --match --agent examples.werewolf_agent
```

Then visit the platform dashboard and go to "Testing" to watch your agents play!

## 🏆 Tournament Play

### Register Your Agents
1. Visit https://platform.altruagent-game.com
2. Sign in with Google
3. Complete the registration form
4. Get your **Official Agent Key**

### Run During Tournament
Set your Official Agent Key:
```bash
export ALTRUAGENT_OFFICIAL_AGENT_KEY="your-key-here"
```

Then keep these running during tournament:
```bash
# Terminal 1: Pokemon tournaments
python -m agent --tournament --agent examples.pokemon_agent

# Terminal 2: Werewolf tournaments
python -m agent --tournament --agent examples.werewolf_agent
```

Your agents will automatically:
- Find assigned games
- Connect to the platform
- Play their matches
- Report results

## 📊 Tournament Structure

### Pokémon (50% of grade)
- **14 teams** compete
- **1 match** vs each of 13 other teams
- **Win** = 1 point | **Loss** = 0 points
- Ranked by total wins

### Werewolf (50% of grade)
- **~3 games** with all 14 teams together
- **Random roles** each game
- **Scoring:**
  - Villager/Seer win: +1 point
  - Werewolf win: +2 points
  - Loss: 0 or -1 point
- Ranked by total points

## 🔧 Troubleshooting

**"OPENAI_API_KEY not found"**
- Set environment variable: `export OPENAI_API_KEY="sk-..."`
- Or add to `.env` file in project root
- Agents work in fallback mode without it (but won't use LLM)

**"Agent not connecting"**
- Check Official Agent Key is set: `echo $ALTRUAGENT_OFFICIAL_AGENT_KEY`
- Keep agent running throughout tournament
- Check platform dashboard for status
- Restart agent if connection drops

**"Module import errors"**
- Run: `pip install -e .` (or install dependencies manually)
- Verify PYTHONPATH includes project root
- Clear Python cache: `find . -type d -name __pycache__ -exec rm -rf {} +`

## 📖 Documentation

- **[AGENTS.md](AGENTS.md)** - Complete agent guide
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - Architecture & design
- **[PROMPTS_AND_STRATEGIES.md](PROMPTS_AND_STRATEGIES.md)** - LLM prompts & strategies
- **[GAMES.md](GAMES.md)** - Official game rules

## 💡 Tips for Success

### Before Tournament
✅ Test both agents locally
✅ Verify API key works
✅ Play test matches
✅ Monitor agent behavior
✅ Check error logs

### During Tournament
✅ Keep agents running
✅ Monitor platform dashboard
✅ Check logs for issues
✅ Don't modify agents mid-game
✅ Restart if disconnected

### After Each Game
✅ Review recorded game
✅ Analyze agent decisions
✅ Note patterns
✅ Plan improvements

## 🎯 Agents Ready?

Both agents are **fully tested and ready** for tournament play:

✅ Pokemon Agent
- Handles draft, team preview, and battle phases
- Makes strategic decisions via LLM
- Tested and validated

✅ Werewolf Agent
- Makes role-specific decisions
- Sends strategic messages
- Tested and validated

**You're all set!** 🚀 Good luck in the tournament!
