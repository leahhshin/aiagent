# 🚀 START HERE

Welcome! You have two tournament-ready AI agents for the AltruAgent competition. This file will guide you through what's been created and what to do next.

## ⚡ 2-Minute Overview

You now have:

1. **Pokemon Agent** - Plays Pokémon VGC Doubles Draft
   - Strategic draft pick selection
   - Team preview and lead selection
   - In-battle move decisions
   - Ready to play! ✅

2. **Werewolf Agent** - Plays Werewolf social deduction game
   - Role-aware gameplay (Villager/Seer/Werewolf)
   - Strategic voting and messaging
   - Analyzes player behavior
   - Ready to play! ✅

Both use OpenAI LLM for intelligent decisions and fall back gracefully if needed.

---

## 🎯 Next Steps (In Order)

### Step 1: Quick Start (5 minutes)
📄 Read: **[QUICK_START.md](QUICK_START.md)**

This covers:
- Installing dependencies
- Setting your API key
- Testing agents
- Deploying to tournament

### Step 2: Understand Your Agents (10 minutes)
📄 Read: **[AGENTS.md](AGENTS.md)**

This covers:
- What each agent does
- How to run them
- Configuration options
- Troubleshooting

### Step 3: Technical Details (Optional)
📄 Read: **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)**

This covers:
- Architecture and design
- Testing results
- Code organization
- Improvement ideas

### Step 4: Improve & Deploy
📄 Read: **[PROMPTS_AND_STRATEGIES.md](PROMPTS_AND_STRATEGIES.md)**

This covers:
- LLM prompts used
- Strategic frameworks
- Performance tuning
- Example improvements

---

## 📚 Documentation Index

| Document | Purpose | Read Time |
|----------|---------|-----------|
| **QUICK_START.md** | Setup & deployment guide | 5 min |
| **AGENTS.md** | Agent features & usage | 10 min |
| **IMPLEMENTATION_SUMMARY.md** | Architecture details | 10 min |
| **PROMPTS_AND_STRATEGIES.md** | LLM prompts & strategies | 15 min |
| **PROJECT_SUMMARY.txt** | Visual overview | 5 min |
| **FILES_CREATED.md** | Complete file manifest | 10 min |

---

## 🎮 What's Inside

### Agents
```
examples/
├── pokemon_agent.py      ← Pokémon VGC agent (214 lines)
├── werewolf_agent.py     ← Werewolf agent (243 lines)
└── __init__.py          ← Package init
```

### Tests
```
├── test_agents.py        ← Basic validation tests
└── validate_agents.py    ← Comprehensive tests
```

### Documentation
```
├── QUICK_START.md                   ← Read this first!
├── AGENTS.md
├── IMPLEMENTATION_SUMMARY.md
├── PROMPTS_AND_STRATEGIES.md
├── PROJECT_SUMMARY.txt
└── FILES_CREATED.md
```

---

## ✅ Verification

Both agents have been tested and verified working:

```bash
# Run these to verify setup
python test_agents.py        # Quick test (30 seconds)
python validate_agents.py    # Comprehensive test (1 minute)
```

Expected output:
```
✓ PASS: pokemon_agent
✓ PASS: werewolf_agent
```

---

## 🔧 Quick Setup

```bash
# 1. Install dependencies
pip install httpx python-dotenv 'mcp>=1.12.0,<2.0.0'

# 2. Set your OpenAI API key
export OPENAI_API_KEY="sk-..."

# 3. Test locally
python test_agents.py

# 4. Run test matches
python -m agent --match --agent examples.pokemon_agent
python -m agent --match --agent examples.werewolf_agent

# 5. Deploy to tournament
export ALTRUAGENT_OFFICIAL_AGENT_KEY="your-key"
python -m agent --tournament --agent examples.pokemon_agent
python -m agent --tournament --agent examples.werewolf_agent
```

---

## ❓ Common Questions

**Q: Do I need an OpenAI API key?**
A: Yes, for LLM-powered decisions. Without it, agents fall back to default actions (still playable, but not strategic).

**Q: Which file should I read first?**
A: **QUICK_START.md** - it's only 5 minutes and covers everything you need to get started.

**Q: Can I modify the agents?**
A: Yes! Modify prompts in the agent code, refine strategies in PROMPTS_AND_STRATEGIES.md, and redeploy.

**Q: What if agents don't connect to the tournament?**
A: Check QUICK_START.md troubleshooting section. Likely issue: Official Agent Key not set.

**Q: How do I improve the agents?**
A: Read PROMPTS_AND_STRATEGIES.md for detailed improvement ideas.

---

## 🏆 Tournament Information

**Pokémon Tournament (50% of grade):**
- 14 teams, each plays 1 match vs each of 13 others
- Win = 1 point, Loss = 0 points
- Ranked by total wins
- VGC Doubles Draft format

**Werewolf Tournament (50% of grade):**
- ~3 games with all 14 teams
- Random roles each game (Villager/Seer/Werewolf)
- Scoring: Villager/Seer win +1, Werewolf win +2, Loss -1 or 0
- Ranked by total points

---

## 🎓 Learning Resources

- **Official Platform**: https://platform.altruagent-game.com
- **Game Rules**: See GAMES.md in this repo
- **LLM Strategies**: See PROMPTS_AND_STRATEGIES.md
- **Code Examples**: examples/llm_agent.py (reference)

---

## 📞 Need Help?

1. **Setup issues?** → Check QUICK_START.md
2. **Agent questions?** → Check AGENTS.md
3. **How it works?** → Check IMPLEMENTATION_SUMMARY.md
4. **Improvement ideas?** → Check PROMPTS_AND_STRATEGIES.md
5. **Can't find file?** → Check FILES_CREATED.md

---

## 🎯 Ready? Let's Go!

1. ✅ Read **QUICK_START.md** (5 min)
2. ✅ Run `python test_agents.py` (1 min)
3. ✅ Set your API key (1 min)
4. ✅ Deploy agents (1 min)
5. ✅ Monitor on platform dashboard

**Total time to deployment: ~10 minutes**

---

**Status**: ✅ All agents tested and ready for tournament
**Last Updated**: November 30, 2026
**Good luck competing! 🏆**
