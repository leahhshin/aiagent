# 🗣️ Werewolf Agent - Why Nobody Was Speaking (FIXED!)

## The Problem
Your Werewolf agent was **silent during discussion phases**. It would:
- ❌ Make voting decisions
- ❌ But NOT say anything during discussion
- ❌ Result: Looked suspicious (staying quiet = sus!)

## Why This Happened
The strategy file only covered **voting decisions**. It didn't include guidance on:
- When to send messages
- What to say during discussion
- How to communicate strategy

The LLM agent can send messages during discussion phases (via `choose_message`), but it needs **strategy guidance** on what to say!

---

## The Fix

### ✅ Updated `werewolf_strategy.md`
Added a complete **MESSAGING section** with:

#### Discussion Phase Examples
```
Day 1: "PlayerX seemed quiet, I'm watching them"
Day 2: "Player3 voted for dead Villager, that's sus"
Day 3: "Let's vote PlayerX because..."
```

#### Role-Specific Messaging
- **Villager:** Ask questions, build consensus, share analysis
- **Seer:** Out wolves with confidence, ask questions if safe
- **Wolf:** Participate normally, coordinate with ally privately

#### Communication Rules
- Keep messages SHORT (1-2 sentences)
- Be DIRECT and CONFIDENT
- Use vote_history to back up claims
- Never stay completely silent

---

## How It Works Now

### During Each Game:
1. **Day 1 Voting Phase:**
   - LLM reads strategy (includes messaging guidance)
   - Sends message: "PlayerX is quiet, let's watch them"
   - Votes for quiet player
   - Sounds natural and engaged ✓

2. **Day 2 Voting Phase:**
   - LLM analyzes vote_history from yesterday
   - Sends message: "Player3 voted for dead villager, sus"
   - Votes for suspicious player based on evidence
   - Shows good reasoning ✓

3. **Day 3 Voting Phase:**
   - LLM continues building case
   - Sends message with final analysis
   - Makes confident vote
   - Looks like skilled player ✓

### Result:
- ✅ Agent speaks during discussion
- ✅ Messages are contextual and smart
- ✅ Voting has explanation
- ✅ Less suspicious (not silent)
- ✅ Better coordination

---

## Game Summary Template

Created `GAME_SUMMARY_TEMPLATE.md` to help you track:
- Messages sent each day
- Voting decisions and reasoning
- Game outcomes
- Performance metrics

**How to use:**
1. After each game, copy the template
2. Fill in what your agent said
3. Track vote accuracy
4. Note improvements

**Example entry:**
```
Day 1 Message: "PlayerX seemed quiet, let's vote them"
Your Vote: Voted for Player5
Outcome: Eliminated Player5 (Villager) - WRONG
Analysis: Needed to look at other factors
```

---

## Expected Improvements

| Before | After |
|--------|-------|
| Stays silent all game | Speaks every day |
| Looks suspicious | Looks engaged |
| No communication | Clear reasoning |
| Hard to analyze | Easy to track progress |
| Harder to coordinate | Better ally coordination |

---

## Files Changed

### Updated
- ✅ `examples/werewolf_strategy.md` (now includes messaging)

### New
- ✅ `GAME_SUMMARY_TEMPLATE.md` (track progress)

### No Code Changes Needed
- Agent already supports messaging
- Strategy file is automatically loaded
- LLM will use new guidance immediately

---

## Ready to Test!

Your agent will now:
1. ✅ Participate in discussion
2. ✅ Send contextual messages
3. ✅ Back up votes with reasoning
4. ✅ Coordinate with allies (if wolf)
5. ✅ Look like a skilled player

**Run next practice game and watch it speak!** 🗣️

```bash
python -m agent --tournament --agent examples.werewolf_llm_agent
```

The agent should now send messages and vote with explanations during each game. 🎉

---

## Tracking Progress

Use the game summary template to track:
- How many messages sent per game
- Message quality (contextual vs random)
- Vote accuracy improving over time
- Role-specific performance

This will help you see if the messaging guidance is working!

---

## Next Steps
1. Run a practice game
2. Use `GAME_SUMMARY_TEMPLATE.md` to analyze it
3. See if messaging improved
4. Report performance metrics
5. Adjust strategy based on results

Good luck! 🚀
