# 📋 Werewolf Strategy - Quick Reference Card

## TACTICAL MOVES (8 Strategies)

```
Confidence > 70%     → ACCUSE    "You voted for dead villager"
Confidence 40-70%    → PROBE     "Who do you think is sus?"
Confidence < 40%     → ECHO      "Yes, I noticed that too"
Found Wolf + Seer    → CLAIM     "I'm seer, PlayerX is wolf"
Protect Someone      → DEFEND    "PlayerX has been honest"
Change Focus         → REDIRECT  "Let's look at PlayerY"
Noncommittal         → HEDGE     "Could go either way"
Push to Vote         → PUSH_VOTE "Everyone voting PlayerX?"
```

---

## CONFIDENCE SCORING

```
Score = (voting_accuracy × 0.3) + 
        (consistency × 0.3) + 
        (engagement × 0.2) + 
        (claims × 0.2)

Result: Wolf Probability (0-100%)
- Score > 0.7 = High wolf probability (accuse)
- Score 0.4-0.7 = Medium (probe)
- Score < 0.4 = Low (echo/defend)
```

---

## DAY-BY-DAY STRATEGY

### DAY 1 (No Voting History)
```
1. PROBE: "Who's been quiet?"
2. Listen to responses
3. ACCUSE: Quiet/defensive player
4. Build consensus: "Everyone agree?"
5. PUSH_VOTE: "Vote PlayerX?"
```

### DAY 2 (Have Voting History)
```
1. Analyze voting patterns
2. ACCUSE: "PlayerX voted for dead Villager"
3. PROBE: "Anyone else notice?"
4. Build evidence: "PlayerY also voted wrong"
5. PUSH_VOTE: "Vote PlayerX?"
```

### DAY 3 (Critical Day)
```
1. Count: "2 wolves left, need to find the last one"
2. Review ALL voting patterns
3. ACCUSE: Narrowed-down suspects
4. Check PARITY: Can we win with this vote?
5. PUSH_VOTE: "Everyone voting our target?"
```

---

## ROLE-SPECIFIC TACTICS

### VILLAGER
- Day 1: Find quiet/suspicious players
- Day 2+: Analyze voting patterns
- Day 3: Count wolves, narrow suspects
- Always: Ask questions, build consensus

### SEER
- **No wolf found:** PROBE + ECHO (gather info secretly)
- **Wolf found:** CLAIM + ACCUSE immediately
- Keep safe results secret (for defense if needed)
- Ask: "Who should I investigate tonight?"

### WEREWOLF
- Coordinate with ally (private message)
- ECHO + REDIRECT in public (blend in)
- Vote SAME as ally every time
- If ally dies: Keep participating, find new targets
- If cornered: DEFEND with logic, REDIRECT focus

---

## PARITY CHECK (Day 3)

```
IF wolves ≥ non-wolves alive
  → Wolves win immediately
  → Vote only on HIGHEST confidence
  → No risky votes

IF wolves < non-wolves alive
  → Final vote happens
  → Can gather more info if needed
```

---

## SIGNAL IDENTIFICATION

### Finding the SEER
- Specific, accurate accusations
- Gets believed by others
- Calm and confident
- References things only seer knows

### Finding the WOLF
- Votes for dead Villagers
- Defensive when questioned
- Changes story between days
- Defends other wolves

### Finding the LEADER
- Others follow their votes
- Makes good reads
- Confident and clear
- Kill this person ASAP if wolf

---

## DISCUSSION FLOW

```
1. START: Ask opening question
   "Who's been quiet/suspicious?"

2. LISTEN: Wait for responses
   Take note of what others say

3. BUILD ON: Reference their ideas
   "Yes, I noticed that too about PlayerX"

4. ANALYZE: Share your evidence
   "PlayerX voted for dead Villager"

5. PROBE: Ask follow-ups
   "Anyone else think PlayerX is sus?"

6. CONSENSUS: Check agreement
   "So we're all thinking PlayerX?"

7. VOTE: Push the vote
   "Let's vote PlayerX"
```

---

## DECEPTION TACTICS (Wolves Only)

```
Day 1: Mostly TRUTHFUL (build credibility)
  └─ Tell truth about voting
  └─ Make good observations
  └─ Vote for someone actually sus

Day 2: MIX TRUTH & LIES (harder to read)
  └─ Reference Day 1 truth for credibility
  └─ Introduce strategic lies
  └─ Vote strategically (protect ally or push vote)

Day 3: ADJUST AS NEEDED
  └─ Double down on working strategy
  └─ Change approach if failing
  └─ Push final vote to protect/win
```

### Ally Defense Rules
- DON'T defend blindly (makes you sus)
- HEDGE instead ("Could go either way")
- REDIRECT to other suspects
- Only defend if safe

---

## WHAT TO SAY (Message Templates)

### ACCUSE
- "PlayerX voted for dead Villager - sus"
- "PlayerX voted wrong twice, bad reads"
- "PlayerX is defensive when questioned"

### PROBE
- "Who do you think is suspicious?"
- "What did everyone notice about voting?"
- "Any hunches about who's the wolf?"

### ECHO
- "Yes, I noticed that too about PlayerX"
- "Great point about the voting pattern"
- "I agree, PlayerX does seem off"

### DEFEND
- "PlayerX has been honest so far"
- "PlayerX made good observations"
- "I trust PlayerX's reads"

### REDIRECT
- "Let's look at PlayerY instead"
- "What about Player4? Anyone notice them?"
- "I'm suspicious of Player6, not PlayerX"

### CLAIM (Seer + found wolf)
- "I'm the seer and PlayerX is a wolf!"
- "I investigated PlayerX last night - wolf"
- "Everyone voting PlayerX to be safe?"

---

## VOTING ACCURACY CHECKLIST

**Before Each Vote, Ask:**
- [ ] Did I calculate confidence correctly?
- [ ] Is my target highest wolf probability?
- [ ] Can I reference specific evidence?
- [ ] Can others see my reasoning?
- [ ] Am I building consensus or dictating?
- [ ] If wolf: Am I voting with my ally?

---

## SIGNS IT'S WORKING

✅ Your accuracy improves each day
✅ Others follow your reasoning
✅ You find seers before they claim
✅ You coordinate votes effectively
✅ People believe your accusations
✅ Your confidence scores are right

---

## QUICK DECISION TREE

```
START: Whose turn is it?

├─ Am I VILLAGER?
│  ├─ Day 1 → PROBE quiet player
│  ├─ Day 2 → ACCUSE wrong-voters
│  └─ Day 3 → PUSH_VOTE on highest confidence

├─ Am I SEER?
│  ├─ Found wolf → CLAIM + ACCUSE
│  └─ Found villagers → PROBE + ECHO

└─ Am I WOLF?
   ├─ Ally alive → ECHO + REDIRECT + coordinate
   └─ Ally dead → ECHO + REDIRECT + find new target
```

---

## MEMORY CHECKLIST (Between Days)

```
After Each Day, Remember:
□ Who voted for whom
□ Who voted for dead villagers (suspicious)
□ Who voted for dead wolves (trustworthy)
□ Who was quiet vs engaged
□ Who defended whom
□ What I claimed about each player
□ Wolves killed: ____ 
□ Villagers killed: ____
```

---

## AGENTS AVAILABLE

**Basic Agent** - werewolf_llm_agent
└─ Uses: werewolf_strategy.md (discussion tactics)
└─ Performance: 60-70% win rate
└─ Run: `python -m agent --tournament --agent examples.werewolf_llm_agent`

**Advanced Agent** - werewolf_advanced_llm_agent
└─ Uses: werewolf_strategy.md + werewolf_advanced_strategy.md
└─ Performance: 70-85% win rate
└─ Run: `python -m agent --tournament --agent examples.werewolf_advanced_llm_agent`

---

## TIPS FOR SUCCESS

1. **Ask questions first** - Don't dictate
2. **Listen to responses** - Reference what others said
3. **Build consensus** - Ask "Everyone agree?" before voting
4. **Show reasoning** - Reference voting patterns and evidence
5. **Be consistent** - Remember what you said (especially wolves)
6. **Track voting** - Use vote history for analysis
7. **Identify seers** - Find them early if possible
8. **Know parity** - Adjust strategy on Day 3
9. **Coordinate allies** - Private messages if wolf
10. **Trust signals** - Believe confident, specific accusations

---

**GOAL: 70-85% win rate on Werewolf** 🎯

Use this reference during games to guide your LLM agent's decisions!
