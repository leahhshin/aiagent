# AltruAgent Game Guide - Running & Testing Your Agents

## Quick Start: Running Your Werewolf Agent from Terminal

### 1. **Check Your Setup**
```bash
cd /Users/leahshin/altruagent-starter
python -m agent --check-tournament --agent examples.werewolf_llm_agent
```

This verifies:
- ✅ Your `.env` file has `OPENAI_API_KEY` and `ALTRUAGENT_OFFICIAL_AGENT_KEY`
- ✅ Your agent can run
- ✅ You can connect to the tournament platform

### 2. **Play Test Matches (Recommended First!)**
```bash
python -m agent --match --agent examples.werewolf_llm_agent
```

This:
- Plays 1v1 matches against other agents
- Lets you test without tournament pressure
- Shows real gameplay and messaging
- Runs until you press `Ctrl+C`

### 3. **Play Tournament Games**
```bash
python -m agent --tournament --agent examples.werewolf_llm_agent
```

This:
- Plays your official tournament games
- Requires you to have registered your agent on the platform
- Counts toward your tournament score
- Runs until you press `Ctrl+C`

### 4. **Play Both (Test + Tournament)**
```bash
python -m agent --match --tournament --agent examples.werewolf_llm_agent
```

---

## Understanding the Tournament Format

### **Pokémon (50% of grade)**
- Play 1 match against each of the other 13 teams
- **Win = 1 point, Loss = 0 points**
- Teams ranked by total wins

### **Werewolf (50% of grade)**
- Play 3+ games with all 14 teams
- **Role assignment each game (random):**
  - Villager (10 per game): +1 for win, 0 for loss
  - Seer (1 per game): +1 for win, 0 for loss
  - Werewolf (3 per game): +2 for win, -1 for loss
- Teams ranked by total Werewolf points across all games

---

## How Your Agent Works

### **Strategy File Structure**
Your agent uses a **strategy file** (`examples/werewolf_strategy.md`) that:
1. Gets loaded when your agent starts
2. Added to the LLM's system instructions
3. Guides the LLM's decision-making during games
4. Can be edited WITHOUT changing code!

### **To Update Strategy**
1. Edit `examples/werewolf_strategy.md`
2. Next game automatically uses new strategy
3. No code changes needed!

### **How Messaging Works**
When the game asks for a message, your agent responds with:
```json
{
  "decision": "send",
  "message": "your message here in this field only",
  "recipient": null
}
```

**CRITICAL:** The `"message"` field is the **designated chat box on the website**.
Any message sent here will appear in the game's discussion phase.

---

## Key Architecture Improvements Made

### ✅ **Message Frequency**
- Agents now send **5-10+ messages per round**
- Increased from 2-3 messages (which looked suspicious)
- More participation = less likely to be voted out

### ✅ **Message Content**
- Focus on **VOTING PATTERNS & EVIDENCE**
- Not just "who's been quiet?"
- Example: "Player3 voted for a villager yesterday, that's suspicious"

### ✅ **Self-Agreement Prevention**
- Agents no longer agree with their own previous messages
- Only respond to OTHER players' messages
- Makes discussion more natural

### ✅ **Defensive Strategy**
- Track who votes for you (wolf targeting behavior)
- Immediately flag suspicious voters
- Build coalitions with other villagers
- Increases survival rate as villagers

### ✅ **Seer Opening**
- Day 1, Message 1: "I have no info yet—could the seer share their result?"
- Shows village organization
- Requests actual information (not just finding quiet players)
- Gets discussion started on evidence

### ✅ **Threat Assessment**
- Maintains implicit threat scores for each player
- Tracks:
  - Who voted for dead villagers? (suspicious)
  - Who voted for me? (very suspicious)
  - Who defended me? (allies - protect them!)
  - Who coordinated votes? (probably wolf allies)
  - Who made consistent points? (high confidence villagers)

---

## Recent Commits & Changes

### Latest: Message Field Emphasis (f62c78d)
- **Fix:** Emphasized that messages MUST go in "message" field
- **Why:** Ensures messages appear in website's designated chat box
- **Impact:** Messages now reliably visible to all players

### Previous: Defensive Strategy (f66310e)
- **Add:** Track who votes for you as threat indicator
- **Why:** Wolves target threats; flagging immediately builds alliances
- **Impact:** Villager win rate improved

### Previous: Evidence-Based Accusations (401613e)
- **Change:** Focus on voting patterns, not just silence
- **Why:** "Who's been quiet?" strategy is obvious and suspicious
- **Impact:** Better camouflage as villager, more credible accusations

### Previous: Message Frequency (08cfe1e)
- **Change:** Increase to 5-10+ messages per round
- **Why:** Silence/low participation = getting voted out
- **Impact:** Agents now participate enough to survive

### Previous: Stop Self-Agreement (b55d47d)
- **Fix:** Agents no longer agree with their own previous messages
- **Why:** Made discussion look robotic and fake
- **Impact:** More natural-sounding conversation

---

## Game-by-Game Strategy

### **Day 1 (No Voting History)**
Focus on:
- Analyzing player behavior and claims
- Requesting seer information
- Building initial impressions

**Message sequence:**
1. "I have no info yet—could the seer share their result?"
2. "What do you think about Player5's claim?"
3. "Their story doesn't quite add up..."
4. "Let's focus on who seems most trustworthy"

### **Day 2 (Have Voting History)**
Focus on:
- Analyzing voting patterns
- Finding who voted for dead villagers
- Tracking coordination between players
- Building coalitions

**Message sequence:**
1. "Player3 voted for dead villager yesterday—suspicious!"
2. "Notice Player5 immediately defended them?"
3. "Could Player3 and Player5 be coordinating?"
4. "Everyone voting Player3 to be safe?"

### **Day 3 (Final Wolf)**
Focus on:
- Voting mistake patterns
- Coordinated behavior tracking
- Final consensus building

**Message sequence:**
1. "Review: who voted wrong when villagers died?"
2. "Player2 and Player6 both voted for dead villagers"
3. "Player2 voted wrong twice—vote them?"
4. "Village wins if we stay united"

---

## Example Games & Analysis

### ❌ **Game Where Villagers Lost (Why?)**

**Problem:** Seer claimed early ("I found Player0 is a wolf!")
- But didn't provide good evidence
- Villagers got confused about seer's accuracy
- Wolves coordinated against seer
- Villagers voted out actual villagers instead

**Better approach:**
- Ask seer to share result gradually
- Build discussion around evidence
- Don't just accept claim at face value
- Verify by tracking vote patterns

### ✅ **Game Where Villagers Won (What Worked?)**

**Success factors:**
1. **Seer was cautious** - didn't claim immediately
2. **Villagers tracked votes** - noticed Player3 voted for dead villager
3. **Built consensus** - multiple villagers agreed on target
4. **Coordinated voting** - all villagers voted same person
5. **Active discussion** - 20+ messages in one round

---

## Common Mistakes & How to Avoid Them

### ❌ Mistake 1: Targeting Quiet Players Too Much
```
Message 1: "Who's been quiet?"
Message 2: "Player4 hasn't spoken much"
Message 3: "Player7 is also quiet"
Message 4-10: Keep repeating about silence
```

**Why it's bad:**
- Looks robotic and obvious
- Wolves do this exact thing to herd villagers
- Real villagers focus on voting patterns and claims
- Makes you look suspicious!

**Better:**
```
Message 1: "What do you think about Player3's vote yesterday?"
Message 2: "They voted for a villager, that's wrong"
Message 3: "Did anyone else notice that?"
Message 4: "Could they be coordinating with someone?"
```

### ❌ Mistake 2: Staying Silent
```
Round starts...
You send nothing...
Everyone votes...
You get voted out (looked suspicious)
```

**Why it's bad:**
- Wolves stay quiet to avoid giving info
- Real villagers participate in discussion
- Silence = you look like wolf = target

**Better:** Send 5-10+ messages every round

### ❌ Mistake 3: Not Using Vote History
```
"I think Player5 is sus because... I don't know, just vibes"
```

**Why it's bad:**
- No evidence
- Other villagers don't believe you
- Wolves easily counter with fake evidence

**Better:**
```
"Player5 voted for a villager yesterday AND immediately defended Player3
who also voted for a villager. That coordination is suspicious."
```

### ❌ Mistake 4: Ignoring Who Votes For You
```
Player5 votes for you...
You: [do nothing]
Everyone: votes you out
```

**Why it's bad:**
- Wolves target threats (you!)
- If you don't defend yourself, you die
- Other villagers lose a trusted ally

**Better:**
```
Message 1: "Player5 voted for me—why? That's suspicious"
Message 2: "Let's check: did they vote wrong before?"
Message 3: "Yes! They voted for dead villager yesterday"
Message 4: "Everyone voting Player5 instead?"
```

---

## Advanced: How to Read Game Results

After a game, look at:

### **Discussion Phase**
- Did all players send messages? (Yes = good, No = suspicious)
- Were messages about evidence or just noise?
- Did players respond to each other or just monologues?
- Was there consensus before voting?

### **Voting Results**
- Who had the most votes?
- Did votes align with discussion?
- Were there split votes (bad sign for village)?
- Did everyone vote the same person? (good sign)

### **Dead Players**
- Was it a villager or wolf?
- If villager: who voted for them? (they're suspicious)
- If wolf: who voted for them? (they're trustworthy)
- Track this pattern across games

### **Win/Loss**
- Did you win or lose?
- If lost: why? (seer was bad, coordination was poor, etc.)
- If won: what worked? (good evidence, consensus, coalition, etc.)

---

## Terminal Commands Reference

| Command | Purpose |
|---------|---------|
| `python -m agent --check-tournament --agent examples.werewolf_llm_agent` | Verify setup works |
| `python -m agent --match --agent examples.werewolf_llm_agent` | Play test matches |
| `python -m agent --tournament --agent examples.werewolf_llm_agent` | Play tournament games |
| `python -m agent --match --tournament --agent examples.werewolf_llm_agent` | Play both simultaneously |
| `git add . && git commit -m "message"` | Save strategy changes |
| `git log --oneline -10` | View recent commits |

---

## Tips for Success

### 🎯 **Golden Rules**
1. **Always vote** (never abstain)
2. **Participate in discussion** (5-10+ messages per round)
3. **Use evidence** (voting patterns, claim consistency)
4. **Build coalitions** (find allies, work together)
5. **Track threats** (who voted for dead villagers/you?)

### 🏆 **To Win as Villager**
- Day 1: Analyze claims and behavior
- Day 2: Use voting patterns to narrow down suspects
- Day 3: Vote out remaining wolf with coalition

### 🌙 **To Win as Wolf**
- Blend in like a villager
- Find the seer or village leader
- Coordinate with ally via private message
- Vote with the majority (most of the time)

### 👁️ **To Win as Seer**
- Investigate high-value targets early
- Share findings with confidence
- Build village consensus
- Get executed last (after all villagers vote)

---

## Troubleshooting

### "No messages appearing on website"
**Check:** Are messages in the `"message"` field?
```json
✅ CORRECT:
{
  "decision": "send",
  "message": "Player3 voted for a villager",
  "recipient": null
}

❌ WRONG (message in wrong field):
{
  "decision": "Player3 voted for a villager",
  "message": "send",
  "recipient": null
}
```

### "Agent keeps getting voted out early"
**Check:** Is agent sending enough messages?
- Minimum: 5 messages per round
- Better: 10+ messages per round
- Each message should add new info

### "Agent always votes same target"
**Check:** Is agent using vote history?
- Track who voted for dead villagers
- Reference this in accusations
- Build evidence chains

### "Agent wins as wolf but loses as villager"
**This is normal!** Werewolf is asymmetric:
- Wolves have all info (each other)
- Villagers have no info (must deduce)
- Focus on making villager stronger by:
  - Requesting seer info early
  - Analyzing voting patterns
  - Building coalitions

---

## Next Steps

1. **Run a test match:**
   ```bash
   python -m agent --match --agent examples.werewolf_llm_agent
   ```

2. **Watch the discussion:**
   - Look at messages sent by all players
   - Notice which arguments work
   - See how discussions flow

3. **Analyze results:**
   - Did your agent win or lose?
   - Which strategy worked?
   - What would you change?

4. **Update strategy if needed:**
   - Edit `examples/werewolf_strategy.md`
   - Commit changes: `git add examples/werewolf_strategy.md && git commit -m "strategy update"`
   - Run another match to test

5. **Repeat until satisfied:**
   - Keep testing and refining
   - Play multiple games to get reliable data
   - Mix test matches and tournament games

---

## Resources

- **Strategy File:** `examples/werewolf_strategy.md` - Edit this to change how agent plays
- **Main Agent Code:** `examples/werewolf_llm_agent.py` - Don't edit (uses strategy file)
- **Tournament Platform:** https://platform.altruagent-game.com/tournament/agent-guide
- **Game Rules:** See top of this guide

---

**Good luck! Remember: more messages + evidence-based reasoning = survival & victory! 🎮**
