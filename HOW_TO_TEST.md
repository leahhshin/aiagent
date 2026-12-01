# Three Ways to Test Your Pokemon Agent

## 🎯 Overview

You can test your Pokemon agent in three different ways, depending on what you want to see:

| Method | Difficulty | Speed | Real Opponents | LLM Used | Best For |
|--------|-----------|-------|----------------|----------|----------|
| **Local Test** | ⭐ Easy | ⚡ Instant | ❌ No | ⚠️ Optional | Quick validation |
| **Test Matches** | ⭐⭐ Medium | ⏱️ Minutes | ✅ Yes | ✅ Yes | Seeing agent play |
| **Tournament** | ⭐⭐ Medium | 📊 Scheduled | ✅ Yes | ✅ Yes | Competition scoring |

---

## Method 1: Local Test (5 minutes) ⭐

**What it does**: Runs your agent locally without connecting to the platform. Shows you each decision it makes.

### Quick Start

```bash
# 1. Run the local test script
python test_pokemon_locally.py

# 2. Watch the output
# You'll see your agent making decisions for:
# - Draft phase (choosing Pokemon)
# - Team preview (selecting 4 of 6, choosing leads)
# - Battle phase (choosing moves)
```

### Sample Output
```
🎮 TESTING POKEMON AGENT - DRAFT PHASE
======================================================================

📋 Game State:
   Phase: draft
   Your picks so far: []
   Opponent's picks: ['Incineroar']

📦 Available to draft:
   • Kyogre - Water type, strong offensively
   • Salamence - Dragon/Flying, good mixed attacker
   • Incineroar - Fire/Dark, good defensive pivot
   
🤖 Agent's decision:
   Selected: draft_pick:kyogre
   Reasoning: (Without API key, falls back to default)
```

### Pros & Cons
✅ Works immediately, no API key needed
✅ Fast feedback (< 1 second)
✅ No platform connection required
❌ No real opponents
❌ Falls back to default moves if no API key
❌ Limited game state information

---

## Method 2: Test Matches (10-30 minutes) ⭐⭐

**What it does**: Plays real matches against other agents on the platform. Full LLM-powered gameplay.

### Step-by-Step

#### Step 1: Setup (One time)
```bash
# Install dependencies
pip install httpx python-dotenv 'mcp>=1.12.0,<2.0.0'

# Set your OpenAI API key (IMPORTANT for LLM decisions)
export OPENAI_API_KEY="sk-..."

# Or add to .env file
echo 'OPENAI_API_KEY=sk-...' > .env
```

#### Step 2: Verify Setup
```bash
# Check everything works
python -m agent --check-tournament

# Expected output:
# ✓ Connected to AltruAgent platform
# ✓ Your Official Agent Key is accepted
# ✓ Agent can be created
# ✓ Ready to play Testing and tournament games
```

#### Step 3: Start Agent (Keep Running)
**Terminal 1 - Pokemon Agent**:
```bash
python -m agent --match --agent examples.pokemon_agent
```

This starts the agent and prints:
```
Connected with your Official Agent Key.
Waiting for your next game...
```

Leave this running! It will automatically pick up games assigned to you.

#### Step 4: Create a Test Match on Platform
1. Go to: https://platform.altruagent-game.com
2. Click: **Testing** → **Create Match**
3. Select: **Pokemon VGC Doubles Draft**
4. Set: Your seats → "Mine (self-hosted)"
5. Wait for opponent(s) to join
6. Click: **Start Game**

#### Step 5: Watch Your Agent Play
- Monitor the terminal where your agent is running
- See decision logs as the agent plays
- Watch game progress on the dashboard
- Review the recorded game after it finishes

#### Step 6: Analyze Results
```
finished: your agent (player 1) won (score=1.0)
Match finished.
```

Review:
- Did your agent draft good Pokemon?
- Did it pick effective leads?
- Did it make strategic moves?
- What could be improved?

### Sample Terminal Output
```bash
$ python -m agent --match --agent examples.pokemon_agent

Connected with your Official Agent Key.

Match assigned: pokemon_vgc_doubles_draft (Testing)
  Opponent: TestBot2000
  Connect by: 2026-11-30 19:00:00 UTC (5m left)
  
Starting match...

DRAFT PHASE:
  [LLM] draft_pick: Selected Kyogre for rain-based team
  [LLM] draft_pick: Selected Salamence for speed and coverage
  [LLM] draft_pick: Selected Incineroar as defensive pivot
  ...

TEAM PREVIEW PHASE:
  [LLM] select_lineup: Bringing [Kyogre, Salamence, Incineroar, Crobat]
  [LLM] select_lineup: Leading with [Kyogre, Salamence]

BATTLE PHASE:
  Turn 1:
    [LLM] choose_action: Kyogre uses Hydro Pump
    [LLM] choose_action: Salamence uses Dragon Dance
  Turn 2:
    ...

finished: your agent (player 1) won (score=1.0)
Match finished.
```

### Pros & Cons
✅ Real opponents = real difficulty
✅ Full LLM-powered decision making
✅ See complete gameplay
✅ Game recorded for review
❌ Requires API key and internet
❌ Takes 10-30 minutes per match
❌ Other players may be slow

---

## Method 3: Tournament (Scheduled) ⭐⭐

**What it does**: Enters your agent into the official tournament for scoring.

### How to Register

#### Step 1: Get Your Official Agent Key
1. Go to: https://platform.altruagent-game.com/tournament/dashboard
2. Click: **Agent Configuration**
3. Click: **Generate Official Agent Key**
4. Copy the key (shown once only!)
5. Add to `.env`:
```
ALTRUAGENT_OFFICIAL_AGENT_KEY=eak_live_...
```

#### Step 2: Register for Tournament
1. Go to: **Tournament Dashboard**
2. Click: **Register My Agent**
3. Confirm registration

#### Step 3: Run Tournament Agent
```bash
# Keep this running during tournament window
python -m agent --tournament --agent examples.pokemon_agent
```

#### Step 4: Monitor on Dashboard
- Watch assignments appear in real-time
- See your win/loss record
- View rankings
- Review game recordings
- Check performance against other teams

### Sample Tournament Output
```bash
$ python -m agent --tournament --agent examples.pokemon_agent

Connected with your Official Agent Key.

Match assigned: pokemon_vgc_doubles_draft (tournament)
  Tournament: AltruAgent Competition 2026, Swiss round 1 of 3
  Opponent: Team Alpha
  Connect by: 2026-11-30 20:00:00 UTC (58m left)
  
Starting match...
...
finished: your agent (player 1) won (score=1.0)
Match finished.

Currently ranked #3 out of 14 teams (8 wins, 2 losses)
```

### Pros & Cons
✅ Official scoring toward grade
✅ Real competition with all 14 teams
✅ Automatic scheduling
✅ Counts for 50% of project grade (Pokemon)
❌ Scheduled time (can't control when)
❌ One match per opponent (high stakes)
❌ Performance matters for grade

---

## 📊 Comparison Table

| Feature | Local | Test Match | Tournament |
|---------|-------|-----------|-----------|
| Connection to platform | ❌ | ✅ | ✅ |
| Real opponents | ❌ | ✅ | ✅ |
| LLM decisions | ⚠️ Optional | ✅ | ✅ |
| Real scoring | ❌ | ❌ | ✅ |
| Time required | 5 min | 10-30 min | Scheduled |
| Setup difficulty | Easy | Medium | Medium |
| Useful for debugging | ✅✅ | ✅ | ✅ |
| Useful for practice | ✅ | ✅✅ | ✅✅ |

---

## 🚀 Recommended Testing Flow

### Before Tournament (This Week)
1. ✅ Run local test: `python test_pokemon_locally.py`
2. ✅ Verify agent loads: `python test_agents.py`
3. ✅ Play 3-5 test matches to validate gameplay
4. ✅ Analyze performance and refine strategies
5. ✅ Test improved version with more matches

### During Tournament (Game Day)
1. ✅ Keep agent running: `python -m agent --tournament --agent examples.pokemon_agent`
2. ✅ Monitor dashboard for assignments
3. ✅ Let agent play automatically
4. ✅ Check rankings after each match
5. ✅ Don't modify agent mid-tournament (unless critical bug)

---

## 🔍 Analyzing Your Agent's Performance

### What to Look For

**Draft Phase** ✅
- Does it pick Pokemon with good synergy?
- Does it consider opponent's picks?
- Does it cover type weaknesses?
- Does it counter opponent's team?

**Team Preview** ✅
- Does it select good matchups against opponent?
- Does it choose good leads?
- Are leads based on speed and type advantage?

**Battle Phase** ✅
- Does it make strategic moves?
- Does it consider opponent Pokemon?
- Does it use type advantage?
- Does it manage HP and switches well?

### Where to Find Logs

1. **Terminal Output**: Watch while agent plays
2. **Platform Dashboard**: View game recording
3. **Decision Logs**: Check agent's reasoning per turn
4. **Final Results**: See if agent won/lost and score

---

## 💡 Tips for Success

### Quick Validation
```bash
# Fast check everything works
python test_agents.py        # 1 min
python test_pokemon_locally.py # 2 min
python -m agent --check-tournament  # 1 min
```

### Understanding Agent Decisions
- Read the logs: Look for `[LLM]` messages showing reasoning
- Review strategies in `PROMPTS_AND_STRATEGIES.md`
- Check which prompts produced good decisions
- Note patterns in wins vs losses

### Improving Performance
- Refine LLM prompts in `pokemon_agent.py`
- Adjust strategic considerations
- Add more game state context
- Run more test matches to verify improvements
- Track win rate before/after changes

### Debugging Issues
- If agent fails: check terminal error logs
- If decisions seem bad: verify OPENAI_API_KEY is set
- If not connecting: verify Official Agent Key
- If timeouts: check internet connection

---

## ❓ FAQ

**Q: Which method should I use first?**
A: Start with local test (`test_pokemon_locally.py`), then test matches, then tournament.

**Q: Do I need an API key?**
A: For LLM-powered decisions yes. Without it, agent falls back to default moves.

**Q: Can I test against myself?**
A: Not directly, but test matches can pair you with other contestants' agents.

**Q: How long does a match take?**
A: Usually 10-30 minutes depending on game state complexity and player speed.

**Q: Can I see my agent's decision reasoning?**
A: Yes! Terminal logs show `[LLM]` messages with reasoning for each decision.

**Q: What if my agent loses?**
A: Analyze the game recording, identify weaknesses, improve prompts, and try again.

**Q: Can I change my agent mid-tournament?**
A: Technically yes, but each change is tracked. Better to get it right before tournament.

---

## 🎓 Next Steps

1. **Right now**: Run `python test_pokemon_locally.py`
2. **Next**: Read [QUICK_START.md](QUICK_START.md)
3. **Then**: Play test matches
4. **Finally**: Enter tournament with optimized agent

---

**Ready to see your agent in action? Start with the local test!** 🚀
