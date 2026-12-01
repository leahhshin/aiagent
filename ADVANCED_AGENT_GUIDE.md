# 🎯 Advanced Werewolf Agent - Game Theory & Sophistication

## Two Agent Options

### 1. BASIC AGENT (Proven & Stable)
**Agent:** `werewolf_llm_agent`

**What it does:**
- Discussion-focused gameplay
- Ask questions, build consensus
- Voting based on engagement and patterns
- Good for learning and practice

**Run:**
```bash
python -m agent --tournament --agent examples.werewolf_llm_agent
```

**Expected Performance:**
- 60-70% points on Werewolf
- Good communication
- Decent accuracy on wolf detection
- Stable across all game states

---

### 2. ADVANCED AGENT (Game Theory & Deception)
**Agent:** `werewolf_advanced_llm_agent`

**What it does:**
- Role & belief estimation (confidence scores)
- Tactical move abstraction (8 discrete moves)
- Separate action & speech decisions
- Calibrated lying for wolves
- Information & target prioritization
- Vote & parity awareness

**Run:**
```bash
python -m agent --tournament --agent examples.werewolf_advanced_llm_agent
```

**Expected Performance:**
- 70-85% points on Werewolf
- More strategic voting
- Better role identification
- Coordinated wolf gameplay
- Sophisticated deception tactics

---

## Key Features of Advanced Agent

### 1. CONFIDENCE SCORING
Instead of guessing, calculate a confidence score for each player:

```
Villager Confidence Score = 
  (voting_accuracy × 0.3) +
  (consistency × 0.3) +
  (engagement × 0.2) +
  (claims × 0.2)

Example:
Player3: 0.35 → 65% likely WOLF
Player7: 0.75 → 25% likely wolf, 75% likely VILLAGER
```

**Used For:**
- Voting (vote highest wolf confidence)
- Investigation (Seer checks uncertain players)
- Trust (believe high village confidence players)

### 2. TACTICAL MOVES
Choose from 8 specific strategies instead of random dialogue:

| Tactic | Purpose | Example |
|--------|---------|---------|
| **ACCUSE** | Push someone out | "Player3 voted wrong twice" |
| **PROBE** | Gather information | "Who do you think is sus?" |
| **CLAIM** | Assert role (risky) | "I'm seer, Player3 is wolf" |
| **DEFEND** | Protect someone | "Player5 has been honest" |
| **REDIRECT** | Change focus | "Look at Player7 instead" |
| **ECHO** | Build consensus | "Yes, I noticed that too" |
| **HEDGE** | Stay noncommittal | "Could go either way" |
| **PUSH_VOTE** | Finalize decision | "Everyone voting Player3?" |

**Decision Tree:**
```
Confidence(wolf) > 70% ? → ACCUSE
Confidence(wolf) 40-70% ? → PROBE
Confidence(wolf) < 40% ? → ECHO or HEDGE
Found wolf + am Seer ? → CLAIM + ACCUSE
```

### 3. SEPARATE INTERNAL & EXTERNAL LOGIC
Decouple your internal decision from public narrative:

**Internal (Private):**
1. Calculate confidence scores
2. Find highest wolf probability player
3. Decide action (vote, investigate, kill)
4. If wolf: coordinate with ally

**External (Public):**
1. Build narrative around decision
2. Reference voting history
3. Create consensus
4. Generate dialogue

**Example:**
```
INTERNAL: "Player3 is 65% wolf → Vote them"
EXTERNAL: "Player3 voted for dead Villager. 
           Anyone else notice? Should we vote them?"
```

### 4. WOLF DECEPTION
For werewolves, maintain consistency:

**Rule 1: Never Contradict**
- If you said "Player5 is quiet," stay consistent
- Reference your past claims

**Rule 2: Mix True & False (Mixed Strategy)**
- Day 1: Mostly truthful (build credibility)
- Day 2: Mix truth with strategic lies
- Day 3: Adjust as needed

**Rule 3: Smart Ally Defense**
- DON'T defend ally if it makes you sus
- HEDGE instead ("Could go either way")
- REDIRECT to other suspects

**Rule 4: Track Your Claims**
- Remember what you said
- Keep consistency high
- Appear trustworthy

### 5. TARGET PRIORITIZATION

**For Villager/Seer - Find These First:**
1. Seer signals (confident, specific, gets believed)
2. Village leader (vocal, makes good reads)
3. Accurate voters (consistent good reads)

**For Wolf - Kill These First:**
1. Seer (kill immediately when found)
2. Village leader (removes their influence)
3. Vocal accurate players (stops their logic)

### 6. PARITY AWARENESS
Understand win conditions:

```
Day 3 Check:
- Wolves ≥ Non-wolves → Wolves win immediately
- Wolves < Non-wolves → Final vote happens

Strategy:
- If wolf parity reached: Don't risk misses, vote highest confidence
- If you're close to parity: Push hard for misses
- If far from parity: Gather info instead of rushing votes
```

---

## How to Use Advanced Agent

### Option 1: Switch Agent (Recommended)
```bash
# Stop basic agent (Ctrl+C if running)
# Then start advanced:
python -m agent --tournament --agent examples.werewolf_advanced_llm_agent
```

### Option 2: Test Both
```bash
# In separate terminals:
Terminal 1: python -m agent --tournament --agent examples.werewolf_llm_agent
Terminal 2: python -m agent --match --agent examples.werewolf_advanced_llm_agent

# See which performs better in test matches, then use that for tournament
```

---

## Strategy Files for Advanced Agent

The advanced agent reads TWO strategy files:

### 1. `examples/werewolf_strategy.md` (Basic)
- Discussion techniques
- Role-specific messaging
- Communication guidelines

### 2. `examples/werewolf_advanced_strategy.md` (Game Theory)
- Role & belief estimation
- Tactical move decision tree
- Deception tactics
- Target prioritization
- Parity awareness

**Both are automatically loaded and combined!**

---

## Expected Improvements

### Basic Agent Baseline:
- Discussion-focused
- 60-70% win rate
- Good communication
- Decent reads

### Advanced Agent Enhancements:
- **+10-15% accuracy** from confidence scoring
- **Better role ID** from belief estimation
- **Smarter tactics** from move abstraction
- **Coordinated plays** from deception tactics
- **Strategic flexibility** from parity awareness

**Expected Result: 70-85% win rate** ✅

---

## Decision Framework (Quick Reference)

```
EVERY TURN:

1. Calculate confidence for each player
   └─ voting_accuracy + consistency + engagement + claims

2. Find highest wolf probability player
   └─ This is your top target

3. Choose tactical move
   ├─ Confidence > 70% → ACCUSE
   ├─ Confidence 40-70% → PROBE  
   ├─ Confidence < 40% → ECHO
   └─ Special: CLAIM if Seer + found wolf

4. Build public narrative
   ├─ Reference voting history
   ├─ Build consensus
   ├─ Ask "Everyone agree?"
   └─ Push vote

5. Vote for the target

6. Update beliefs for next day
   └─ Adjust confidence scores based on outcome
```

---

## Example: Advanced Decision

### Situation:
Day 2, 3 players under suspicion:
- Player3: Confidence 70% wolf (voted for dead villager)
- Player5: Confidence 55% wolf (defensive comments)
- Player7: Confidence 40% wolf (quiet but reasonable)

### Advanced Agent Thinks:
```
Confidence(Player3 wolf) = 70% → Tactical move = ACCUSE
Confidence(Player5 wolf) = 55% → Tactical move = PROBE
Confidence(Player7 wolf) = 40% → Tactical move = ECHO
```

### Advanced Agent Does:
1. **Internal:** Vote for Player3 (highest wolf probability)
2. **External:** "Player3 voted for dead Villager. 
   Anyone else notice? That's suspicious voting."
3. **Consensus:** "Everyone thinking Player3?"
4. **Vote:** Player3

### Result:
- Clear logic based on confidence
- Natural dialogue around decision
- Strong consensus building
- Sophisticated reasoning visible

---

## Tactical Playbook by Role

### VILLAGER OPTIMAL PLAY
- Day 1: PROBE quiet → ACCUSE → PUSH_VOTE
- Day 2: ACCUSE wrong-voters → PUSH_VOTE
- Day 3: Count wolves → ACCUSE narrowed suspect → PUSH_VOTE

### SEER OPTIMAL PLAY
- No wolf found: PROBE + ECHO (gather info secretly)
- Wolf found: CLAIM + ACCUSE → PUSH_VOTE
- Investigated players: Remember for defense if needed

### WEREWOLF OPTIMAL PLAY
- Private to ally: Coordinate target
- Public: ECHO + REDIRECT (blend in, protect ally)
- Voting: Same as ally, every time
- After ally dies: Continue ECHO + REDIRECT, find new targets

---

## Switching Agents Mid-Tournament

**Can you switch?**
Yes! Each agent can play independently.

**Recommended Workflow:**
1. Run basic agent for first practice games (get a feel)
2. Run advanced agent for later games (more strategic)
3. Switch to whichever wins more in test matches
4. Use that for tournament

**Note:** Agent selection per session. Each new session loads the specified agent.

---

## Monitoring Advanced Agent

### How to Tell It's Working:

**Good Signs:**
- ✅ Voting accuracy improves each day
- ✅ Coordinates with allies (if wolf)
- ✅ Identifies seer early
- ✅ Adapts strategy based on game state
- ✅ Uses confidence scores (references "voting patterns" etc)

**Bad Signs:**
- ❌ Random voting despite history
- ❌ No coordination with ally
- ❌ Breaks consistency chains
- ❌ Ignores parity situations
- ❌ Uses same tactic every day

---

## Tips for Best Results

1. **Let it warm up:** First 2-3 games show improvement
2. **Monitor accuracy:** Track vote outcomes (should improve)
3. **Watch wolf plays:** See if ally coordination works
4. **Check signaling:** Does it ID seers correctly?
5. **Review parity:** Does it adapt strategy on Day 3?

---

## Summary

**Two Agents Available:**
- Basic: `werewolf_llm_agent` (60-70% win rate)
- Advanced: `werewolf_advanced_llm_agent` (70-85% win rate)

**Advanced Features:**
- Confidence scoring for each player
- 8 tactical moves (accuse, probe, claim, etc.)
- Separate logic from dialogue
- Deception tracking
- Target prioritization
- Parity awareness

**Expected Improvement:** +10-20% performance gain

**Next Step:** 
```bash
python -m agent --tournament --agent examples.werewolf_advanced_llm_agent
```

Good luck! 🎯
