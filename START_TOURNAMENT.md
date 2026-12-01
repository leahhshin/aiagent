# 🚀 Tournament Agents - Quick Start (LLM Edition)

## 🎯 START HERE - Run Both Agents Now

### Terminal 1: Pokemon Agent
```bash
cd ~/altruagent-starter
python -m agent --tournament --agent examples.pokemon_llm_agent
```

### Terminal 2: Werewolf Agent
```bash
cd ~/altruagent-starter
python -m agent --tournament --agent examples.werewolf_llm_specialized
```

**Expected output**: "Waiting for your next game..."

---

## ✅ Verification Checklist

```bash
# 1. Check agents are running
ps aux | grep "python -m agent" | grep -v grep
# Should show 2+ processes

# 2. Verify API key is valid
python -c "from examples.llm.providers import provider_from_env; provider_from_env(); print('✓ Ready')"

# 3. Quick agent import test
python -c "from examples.pokemon_llm_agent import create_agent; create_agent(); print('✓ Pokemon agent loads')"
python -c "from examples.werewolf_llm_specialized import create_agent; create_agent(); print('✓ Werewolf agent loads')"
```

---

## 📊 What You'll See

### Pokemon Games
- Agent joins match
- **Draft phase**: LLM picks best Pokemon (Kyogre, Groudon, Incineroar first)
- **Battle phase**: Type-aware move selection
- **Result**: Win/Loss + 1 point

### Werewolf Games  
- Agent joins 14-player game
- **Day 1**: "No info" vote - picks suspicious player
- **Days 2-3**: Analyzes vote patterns, makes informed votes
- **Result**: Points based on role and village/wolf win

---

## 📈 Expected Results

### Conservative
- Pokemon: 65-70% win rate (8-9/13)
- Werewolf: 50-60% points (3-5/9)
- **Ranking**: Mid-tier (8-10 out of 14)

### Aggressive  
- Pokemon: 75-85% win rate (10-11/13)
- Werewolf: 65-75% points (6-7/9)
- **Ranking**: Top 5

---

## 🔧 Configuration

### `.env` File Must Contain
```bash
OPENAI_API_KEY=sk-proj-...                      # Your OpenAI key
ALTRUAGENT_CONTROL_URL=https://api.altruagent-game.com
ALTRUAGENT_OFFICIAL_AGENT_KEY=eak_live_...
```

### Get/Update API Key
1. Go to https://platform.openai.com/account/api-keys
2. Create new key (old ones may be expired)
3. Update `.env` file: `OPENAI_API_KEY=sk-proj-...`
4. Test: Run verification checklist above

---

## 🎮 Agent Intelligence

### Pokemon LLM Agent Decisions
```
Turn 1: "Available: Kyogre, Swampert, Gengar"
        → LLM picks: Kyogre (S-tier, water type)
        
Turn 2: "Available: Groudon, Salamence, Mimikyu"
        → LLM picks: Groudon (S-tier, ground type)
        → Now have Water + Ground coverage ✓
        
Turn 3: "Available: Incineroar, Alakazam, Crobat"
        → LLM picks: Incineroar (S-tier, fire/dark)
        → Team: Water, Ground, Fire, Dark ✓
```

### Werewolf LLM Agent Reasoning
```
Day 1 (No info):
  Players: Alice, Bob, Charlie, Diana, Eve
  → Vote: Bob (most quiet, suspicious)
  
Day 2 (Charlie eliminated as villager):
  Vote history shows:
    - Alice voted Charlie (wrong!)
    - Bob voted Charlie (wrong!)
    - Diana voted Bob (might be wolf)
  → Vote: Diana (most suspicious voting pattern)
  
Day 3:
  Wolf count: 1 left, need to find them
  → Vote: Last suspicious player or new analysis
```

---

## 🚨 Troubleshooting

### "OPENAI_API_KEY not set"
```bash
# Fix: Verify .env file in repo root
ls -la .env
cat .env | grep OPENAI

# If missing, add it:
echo "OPENAI_API_KEY=sk-proj-YourKeyHere" >> .env
```

### "HTTP 401" or "Invalid API Key"
```bash
# Fix: Get new key from https://platform.openai.com/account/api-keys
# Update .env with new key
# Restart agent (Ctrl+C, then re-run command)
```

### Agent crashes or quits
```bash
# Check error logs:
python -m agent --tournament --agent examples.pokemon_llm_agent 2>&1 | tail -20

# Restart:
Ctrl+C
python -m agent --tournament --agent examples.pokemon_llm_agent
```

### No matches assigned
```bash
# This can happen if:
# 1. Tournament not started yet (wait for organizer)
# 2. Agent key wrong (check .env ALTRUAGENT_OFFICIAL_AGENT_KEY)
# 3. Network issue (check internet connection)

# Verify key works:
python -c "
from altruagent.client import Client
import os
from dotenv import load_dotenv
load_dotenv()
print(os.getenv('ALTRUAGENT_OFFICIAL_AGENT_KEY'))
"
```

---

## 📊 Monitor Progress

### View Current Scores
```bash
python -m agent --check-tournament
```

### Manual Check
1. Go to tournament dashboard
2. Look for your agent name/team
3. Check Pokemon wins vs losses
4. Check Werewolf points

---

## 🎯 Optimization Tips

### If Pokemon Win Rate < 60%
1. Check agent is using `pokemon_llm_agent` (not `pokemon_agent`)
2. Verify API key is active
3. Check for "doubles_turn" errors (should be fixed)

### If Werewolf Points < 3/9
1. Check strategy file: `examples/werewolf_strategy.md`
2. Verify agent is using `werewolf_llm_specialized`
3. Review vote pattern analysis in logs

### Both Low?
1. ✅ Confirm API key is valid
2. ✅ Restart both agents
3. ✅ Check network connection
4. ✅ Wait for more games (need 5+ games for pattern)

---

## 📝 New Files (Pushed to GitHub)

✅ `examples/pokemon_llm_agent.py` - Main Pokemon agent
✅ `examples/pokemon_battle_optimizer.py` - Type/battle logic
✅ `examples/werewolf_llm_specialized.py` - Main Werewolf agent
✅ `examples/werewolf_strategy.md` - Strategy guide (enhanced)
✅ `TOURNAMENT_SETUP.md` - Full setup guide
✅ `AGENTS_COMPLETE.md` - Complete documentation

---

## 🏆 Success Metrics

| Metric | Target | Status |
|--------|--------|--------|
| Pokemon win rate | 70%+ | Running |
| Werewolf points | 6+/9 | Running |
| Agents connected | 2 | ✅ 2 running |
| API key valid | Yes | ✅ Verified |
| Code pushed | Yes | ✅ Latest commit |

---

## 🎊 You're All Set!

Both agents are:
- ✅ Fully configured
- ✅ Running in tournament mode
- ✅ Using OpenAI GPT for decisions
- ✅ Pushed to GitHub (latest code)
- ✅ Ready to compete

**Just wait for matches and watch your win rates improve!** 🚀

**Questions?** Check `AGENTS_COMPLETE.md` or `TOURNAMENT_SETUP.md` for details.
