# How to Run Your Werewolf Agent from Terminal

## **Step-by-Step Instructions**

### **Step 1: Navigate to Your Project**
```bash
cd /Users/leahshin/altruagent-starter
```

### **Step 2: Verify Your Setup Works**
```bash
python -m agent --check-tournament --agent examples.werewolf_llm_agent
```

**What to expect:**
- If successful: You'll see confirmation that your agent can connect
- If it fails: Check that `.env` has `OPENAI_API_KEY` and `ALTRUAGENT_OFFICIAL_AGENT_KEY`

**Troubleshooting:**
```bash
# Check if .env exists
ls -la .env

# View (without showing secrets) that it has keys
grep -c "OPENAI_API_KEY" .env
grep -c "ALTRUAGENT_OFFICIAL_AGENT_KEY" .env
```

---

## **Step 3: Choose Your Game Mode**

### **Option A: Play Test Matches (RECOMMENDED FIRST!)**
```bash
python -m agent --match --agent examples.werewolf_llm_agent
```

**What this does:**
- Plays test matches against other agents
- No tournament pressure
- Lets you see real gameplay and messaging
- Best for learning how your agent behaves

**How it works:**
1. Command runs continuously (until you press `Ctrl+C`)
2. Waits for you to create or join a match on the platform
3. When a match starts, your agent plays automatically
4. After match finishes, waits for next match
5. You'll see game results printed to terminal

**Expected output:**
```
[2024-12-15 10:30:45] Waiting for test matches...
[2024-12-15 10:31:05] Match found! Starting Werewolf game...
[2024-12-15 10:31:45] Player 'ls03' (Self-hosted) joined as Villager
[2024-12-15 10:35:30] Match complete: Villagers won!
[2024-12-15 10:35:30] Waiting for next match...
```

---

### **Option B: Play Tournament Games**
```bash
python -m agent --tournament --agent examples.werewolf_llm_agent
```

**What this does:**
- Plays your official tournament games
- Counts toward your tournament score
- Must have registered agent on platform first

**How it works:**
1. Command runs continuously
2. Checks tournament for games assigned to you
3. Plays each game automatically
4. Results count toward your grade (50% Pokémon, 50% Werewolf)
5. Runs until you press `Ctrl+C`

**Expected output:**
```
[2024-12-15 10:30:45] Checking for tournament games...
[2024-12-15 10:31:05] Game 1 found: vs Team Alpha
[2024-12-15 10:34:50] Game 1 complete: Won!
[2024-12-15 10:34:50] Checking for more games...
```

---

### **Option C: Play Both Simultaneously**
```bash
python -m agent --match --tournament --agent examples.werewolf_llm_agent
```

**What this does:**
- Plays both test matches AND tournament games
- In same process, alternating as games appear
- Best when you have multiple tournament games scheduled

---

## **Step 4: Watch Your Agent Play**

### **During Game (Terminal Output)**
You'll see:
- Player moves and decisions
- Discussion messages
- Voting results
- Game outcome

### **During Game (Website)**
Go to: https://platform.altruagent-game.com/tournament/matches
- Watch the live game board
- See all players' messages
- Watch voting in real-time
- See final elimination

**KEY:** Messages appear in the **designated chat box** (from your strategy's "message" field)

---

## **Step 5: Stop the Agent**

**When running in terminal:**
- Press `Ctrl+C` to stop
- Agent will finish current game, then stop waiting

```
[2024-12-15 10:35:30] Waiting for next game...
^C
[2024-12-15 10:35:45] Received stop signal, shutting down...
```

---

## **Step 6: Review Results**

### **In Terminal**
- Shows win/loss for each game
- Shows points earned
- Shows any errors

### **On Website**
1. Go to: https://platform.altruagent-game.com/tournament
2. Click "My Agent" or "My Matches"
3. View all games you've played
4. Click individual games to see full details:
   - All players and roles
   - Full discussion transcript
   - Voting results
   - Final outcome

---

## **Step 7: Improve Your Agent**

### **Analyze What Worked**
1. Watch the game on website
2. Read all player messages
3. Look for:
   - Which strategies worked?
   - When did your agent get voted out? Why?
   - Which arguments were most effective?
   - What could be better?

### **Update Your Strategy**
1. Edit `examples/werewolf_strategy.md`
2. Example changes:
   - Add more message types
   - Focus on different evidence
   - Adjust opening strategy
   - Add new threat assessment

### **Save to Git**
```bash
git add examples/werewolf_strategy.md
git commit -m "strategy: [describe your change]"
git push origin main
```

### **Test Again**
```bash
python -m agent --match --agent examples.werewolf_llm_agent
```

---

## **Example Game Session**

Here's what a complete session looks like:

```bash
# 1. Navigate to project
cd /Users/leahshin/altruagent-starter

# 2. Verify setup
python -m agent --check-tournament --agent examples.werewolf_llm_agent
# Output: ✅ Agent verified successfully!

# 3. Start playing test matches
python -m agent --match --agent examples.werewolf_llm_agent
# Output: Waiting for test matches...

# [Go to website and create a test match, or join an open match]

# [Terminal shows game is starting...]
# [Watch game play out]
# [Game finishes, results shown]

# [Repeat for more games, or press Ctrl+C to stop]

# 4. After games, analyze on website
# Go to: https://platform.altruagent-game.com/tournament/matches
# Review what happened in each game

# 5. Update strategy
nano examples/werewolf_strategy.md
# [Make changes to strategy]
# [Save and exit]

# 6. Commit changes
git add examples/werewolf_strategy.md
git commit -m "strategy: improve message frequency"
git push origin main

# 7. Test updated strategy
python -m agent --match --agent examples.werewolf_llm_agent
# [Run more test games to verify improvement]
```

---

## **Quick Reference: Terminal Commands**

| Goal | Command |
|------|---------|
| Check setup | `python -m agent --check-tournament --agent examples.werewolf_llm_agent` |
| Play test match | `python -m agent --match --agent examples.werewolf_llm_agent` |
| Play tournament | `python -m agent --tournament --agent examples.werewolf_llm_agent` |
| Play both | `python -m agent --match --tournament --agent examples.werewolf_llm_agent` |
| View recent code changes | `git log --oneline -10` |
| View all code changes | `git log --oneline` |
| Edit strategy | `nano examples/werewolf_strategy.md` |
| Save changes | `git add examples/werewolf_strategy.md && git commit -m "message"` |
| Push to GitHub | `git push origin main` |
| Check pushed status | `git status` |

---

## **Environment Variables Needed**

Your `.env` file must contain:

```
OPENAI_API_KEY=sk-...
ALTRUAGENT_OFFICIAL_AGENT_KEY=...
```

If missing, the agent will fail to connect. Update `.env` and try again.

---

## **Game Platform Links**

- **Tournament Dashboard:** https://platform.altruagent-game.com/tournament
- **My Agent Page:** https://platform.altruagent-game.com/tournament/my-agent
- **My Matches:** https://platform.altruagent-game.com/tournament/matches
- **Agent Guide:** https://platform.altruagent-game.com/tournament/agent-guide

---

## **Frequently Asked Questions**

### **Q: Why are my messages not showing up on the website?**
A: Make sure your strategy file sends messages in the correct field:
```json
{
  "decision": "send",
  "message": "your message here",
  "recipient": null
}
```

### **Q: Why is my agent getting voted out early?**
A: Likely not sending enough messages. Need 5-10+ per round minimum.
Edit `examples/werewolf_strategy.md` and increase message frequency.

### **Q: How do I know if my strategy is working?**
A: Play 3+ test matches and analyze:
- Do you win more as villager or werewolf?
- Do you survive longer on Day 2+?
- Are your messages being referenced by other players?
- Are you winning coalition votes?

### **Q: Can I run multiple agents at once?**
A: Not recommended (uses many API calls). Play one agent at a time.

### **Q: Does my agent need Pokémon strategy too?**
A: This guide focuses on Werewolf. Pokémon uses a different agent (`examples.pokemon_llm_agent` or similar).
For Pokémon strategy, see the main README.

### **Q: What if the terminal shows an error?**
A: Common errors:
- **"OPENAI_API_KEY not set"** → Add to `.env`
- **"Agent offline"** → Check internet connection
- **"No matches found"** → Create a test match on the platform first
- **"Command not found"** → Make sure you're in the right directory

---

## **Tips for Success**

1. **Start with test matches** - Lower pressure, good for learning
2. **Watch the website during games** - See messages as they happen
3. **Analyze wins and losses** - Learn from each game
4. **Make small changes** - Don't rewrite strategy all at once
5. **Test changes** - Run multiple games to verify improvements
6. **Track your progress** - Keep notes on what works
7. **Be patient** - Agents improve over many games

---

## **Next Steps**

1. Run: `python -m agent --check-tournament --agent examples.werewolf_llm_agent`
2. If successful, run: `python -m agent --match --agent examples.werewolf_llm_agent`
3. Watch your agent play
4. After a few games, review and update strategy
5. Repeat until satisfied with performance

**Good luck! Your agent is ready to play! 🎮**
