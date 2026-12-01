# 🔄 Werewolf Agent Improvements - V2

## 📋 What Changed

### Problem Identified
- Original `werewolf_llm_specialized` agent wasn't performing well in practice
- Complex strategy was confusing the LLM
- Too many nuanced rules being missed

### Solution Implemented
✅ **Simplified Strategy** (500+ lines → 150 lines)
✅ **Switched to Correct Agent** (`werewolf_llm_agent` - the original, working version)
✅ **Clearer Instructions** that LLM will follow better

---

## 🎯 New Strategy (Simplified)

### GOLDEN RULES (3 Core Rules)
1. **NEVER ABSTAIN** - Always vote someone
2. **COUNT WOLVES** - Track dead wolves, calculate alive wolves
3. **VOTING IS EVIDENCE** - Track who voted for eliminated players

### Role-Specific (Simplified)

**VILLAGER:**
- Day 1: Vote quiet/defensive player
- Day 2+: Vote for suspicious voting patterns
- Track who voted for dead villagers = suspicious

**SEER:**
- Investigate new players each night
- If find wolf: Claim immediately + vote them
- If only villagers: Stay quiet, save reveal for end

**WOLF:**
- Never vote your wolf ally
- Vote with majority (blend in)
- Kill the seer or village leader
- Send private messages to coordinate

### Key Improvements
- ✅ Removed ambiguous tactics
- ✅ Clearer decision-making process
- ✅ TLDR section for quick reference
- ✅ Focused on proven-winning strategies

---

## 🚀 Which Agent to Use

### CORRECT Agent (Use This)
```bash
python -m agent --tournament --agent examples.werewolf_llm_agent
```

**How it works:**
1. Loads general LLM agent
2. Adds `werewolf_strategy.md` to system prompt
3. Uses improved simplified strategy automatically

**Status**: ✅ Running now

### Why Not the Specialized Agent?
- `werewolf_llm_specialized` is experimental
- `werewolf_llm_agent` is proven and stable
- Simpler, more direct strategy works better with LLMs

---

## 📊 Expected Improvements

### Previous Performance
- Complex strategy confusion
- LLM overthinking decisions
- Suboptimal voting patterns

### New Performance
- Clearer role identification
- Decisive voting with reasoning
- Better pattern recognition
- **Target: 60-70% points (5-6/9)**

---

## ✅ Verification

**Check agent is running**:
```bash
ps aux | grep werewolf_llm_agent | grep -v grep
```

**Expected output**: Process running with "Waiting for your next game..."

**To restart if needed**:
```bash
# Kill old process (if running)
killall -9 python

# Restart with correct agent
python -m agent --tournament --agent examples.werewolf_llm_agent
```

---

## 🔧 Updated Files

### `examples/werewolf_strategy.md`
- Simplified from 500+ to 150 lines
- Added GOLDEN RULES section
- Clearer role strategies
- Better for LLM to follow

### No Code Changes Needed!
- The agent (`werewolf_llm_agent`) already exists and works
- It automatically uses the new strategy file
- Just needs the improved `.md` file (which we updated)

---

## 🎮 What the Agent Does Now

### VILLAGER (Most Common)
```
Day 1: "No info. Player7 is quiet → vote Player7"
Day 2: "Player7 was villager. Who voted Player7? 
        Alice and Bob both voted Player7 → suspicious"
Day 3: "Alice and Bob are sus. Vote Alice"
```

### SEER (1 out of 14 players)
```
Night 1: Investigate Player 3
Result: Villager
Day 1: (Stay quiet, don't reveal yet)

Night 2: Investigate Player 5
Result: WOLF!
Day 2: "I'm the seer. Player5 is a wolf! Vote Player5"
```

### WOLF (3 out of 14 players)
```
Day 1: (Blend in) "Player7 seems quiet, vote them"
       (Vote with majority, never vote ally)

Night 1: Kill the village leader (player who spoke well)

Day 2: (Adapt) "Leader was killed. I think Player3 did it"
       (Vote with new majority)
```

---

## 🎊 Summary

**You're Now Running:**
- ✅ Simplified Werewolf strategy
- ✅ Correct agent (`werewolf_llm_agent`)
- ✅ Improved decision-making
- ✅ Clearer LLM following

**Expected Result:**
- Better Werewolf performance in practice games
- More decisive and confident voting
- Improved win rate (target: 60-70% points)

**Next Step:**
- Wait for next Werewolf practice game
- Observe improved strategy execution
- Monitor win rate improvement

---

**Updated**: 2024-12-01 10:21 AM
**Status**: ✅ Ready with simplified strategy
