# 🎯 Werewolf Advanced Strategy - Game Theory & Deception Tactics

## 🗣️ CRITICAL: YOU MUST SEND MESSAGES CONSTANTLY!

**BEFORE ANYTHING ELSE, UNDERSTAND:**
- Send 10-20+ messages per discussion round (not 2-3!)
- Each message should be SHORT - 1 sentence maximum
- Keep sending until the round ends naturally
- Silence = getting voted out as suspicious
- More messages = more engagement = better perception
- Each tactical move requires a message to implement it
- Voting without discussion is a red flag

**Message Volume is Key:**
Reference agents send 20-25 messages in one discussion round.
Your agent should aim for similar volume - punchy, varied messages.
Quality over brevity - but keep each message SHORT.

**NEVER:**
- Agree with your own messages
- Send the same message twice
- Stay quiet during discussion
- Send messages longer than 1 sentence
- End the round early

**Example:**
- ACCUSE tactic → "Player3 seems suspicious"
- PROBE tactic → "Who do you think?"
- PUSH_VOTE tactic → "Let's vote Player5"

**Message Quality Rules:**
- Each message must add NEW information
- Vary message types: accusations, evidence, questions, agreement, observations
- Don't repeat what you already said
- Don't agree with your own previous statements
- Reference other players' messages, not your own
- Keep messages different from each other - vary the style
- Be conversational and punchy
- Reference voting patterns and behavior

The confidence scores and tactical moves guide WHAT you say, not WHETHER you say something.
You must ALWAYS send messages during discussion - send 10-20+ per round!
Make each one SHORT and UNIQUE!

---

## Core Architecture

### 1. ROLE & BELIEF ESTIMATION
Maintain confidence scores for each player based on:
- **Voting History** - Do they vote consistently? For villagers or wolves?
- **Signaling Theory** - Are they claiming roles? How defensive are they?
- **Claim Consistency** - Do their statements align with dead players' roles?
- **Communication Patterns** - Are they quiet (sus) or engaged (trustworthy)?

**How to Estimate:**
```
Player3 Confidence Score:
- Voted for dead Villager (Day 1): -30% (suspicious)
- Voted for dead Wolf (Day 2): +20% (trustworthy)
- Defensive when questioned: -15% (suspicious)
- Engaged in discussion: +10% (trustworthy)
Result: Player3 = 45% likely villager, 55% likely wolf
```

**Use This For:**
- Who to vote for (lowest village confidence = highest wolf probability)
- Who to investigate as Seer (highest uncertainty)
- Who to trust as Wolf (highest village confidence = good ally)

---

## 2. LATENT STRATEGY ABSTRACTION
Instead of generating random dialogue, cluster your actions into **discrete strategic moves**:

### Available Tactical Moves:

| Move | Purpose | When to Use | Message |
|------|---------|-----------|---------|
| **ACCUSE** | Push someone out | High wolf confidence | "Player3 voted wrong twice - sus" |
| **DEFEND** | Protect someone | Ally or high village confidence | "Player5 has been honest so far" |
| **CLAIM** | Assert role (risky!) | Seer outing wolf OR last resort | "I'm seer, Player3 is wolf" |
| **PROBE** | Ask questions | Gathering info (Seer/Villager) | "Who do you think is sus?" |
| **REDIRECT** | Change focus | Away from you or ally | "Let's look at Player7 instead" |
| **ECHO** | Agree with others | Build consensus/blend in | "Yes, I noticed that too" |
| **HEDGE** | Stay noncommittal | Uncertain (Wolf blending) | "Could go either way" |
| **PUSH_VOTE** | Build consensus | Ready to vote | "Everyone voting Player3?" |

### Strategy Decision Tree:

```
Decision: What to do now?

├─ Am I a VILLAGER?
│  ├─ Day 1 → PROBE (ask questions) → ACCUSE quiet player
│  ├─ Day 2 → ACCUSE players with wrong votes
│  └─ Day 3 → PUSH_VOTE on highest wolf confidence
│
├─ Am I a SEER?
│  ├─ Found wolf? → CLAIM + ACCUSE
│  ├─ Found villagers? → PROBE (keep investigating)
│  └─ Uncertain? → PROBE + ECHO (build info)
│
└─ Am I a WOLF?
   ├─ Ally alive? → ECHO + REDIRECT (protect ally)
   ├─ Ally dead? → REDIRECT + ECHO (blend in)
   ├─ Seer found us? → DEFEND (counter-claim risky)
   └─ Voting? → PUSH_VOTE (with majority)
```

---

## 3. SEPARATE ACTION & SPEECH DECISIONS

**Critical:** Decouple your internal voting logic from what you say publicly.

### Internal Decision (Private):
1. Calculate confidence scores for each player
2. Determine who to vote for based on evidence
3. If wolf: coordinate with ally privately
4. If seer: decide to claim or stay hidden

### External Speech (Public):
1. Build narrative around your decision
2. Reference voting history and claims
3. Create consensus (don't dictate)
4. Align with what others are saying

**Example:**
```
INTERNAL DECISION:
- Player3 confidence: 65% wolf
- Decision: Vote Player3

EXTERNAL SPEECH:
- Reference Day 1: "Player3 voted for dead Villager"
- Ask others: "Anyone else notice that?"
- Build consensus: "So we're voting Player3?"
- Push vote: "Let's eliminate them"

NEVER say internally: "I calculated Player3 is 65% wolf"
```

---

## 4. CALIBRATED LYING & CONSISTENCY (Wolves Only)

### For Werewolves: Keep Deception Consistent

**Rule 1: Never Contradict Yourself**
- If you said "Player5 is quiet," don't later say "Player5 talked a lot"
- If you defended Player7, don't vote them without explanation

**Rule 2: Mix True and False Claims (Mixed Strategy)**
- Day 1: Tell truth about voting (build credibility)
- Day 2: Mix truth with strategic lies (harder to read)
- Day 3: Adjust based on what's needed to win

**Rule 3: Avoid Automatic Ally Defense**
- If your wolf ally looks sus, DON'T defend them blindly
- Instead: Hedge ("Could go either way") or redirect focus
- Defend them ONLY if it doesn't increase your suspicion

**Rule 4: Track Your Claims**
- Remember what you said about each player
- Remember what you claimed your reasoning was
- Consistency = Trustworthiness

**Example Wolf Strategy:**
```
Day 1 (Build Credibility):
- Tell truth: "Player7 has been quiet"
- Vote for someone who actually is sus
- Seem helpful and reasonable

Day 2 (Strategic Deception):
- Reference your Day 1 truth: "Remember I said Player7?"
- Introduce doubt: "Now I'm wondering about Player4..."
- Vote strategically (protect ally or push vote)

Day 3 (Adjust):
- If you're under suspicion: Redirect hard
- If ally is under suspicion: Defend if safe, otherwise hedge
- Push final vote with strong reasoning

Ally Memory:
- Never vote ally
- If ally votes someone, DON'T immediately echo (sus)
- Wait 1-2 messages, then agree (natural)
```

---

## 5. SWINDLE VS. STEALTH ROLES (Werewolf Team)

Coordinate with your wolf ally using **two distinct personas:**

### SWINDLE PERSONA (Active Steer)
- One wolf takes this role
- Leads discussion, makes accusations, pushes votes
- Appears confident and helpful
- Risk: Gets scrutinized more
- Benefit: Can steer group if trusted

**Message Style:**
- "I'm noticing a pattern..."
- "Everyone, we should vote..."
- "Let me analyze this..."

### STEALTH PERSONA (Quiet Blend)
- Other wolf takes this role
- Quiet, asks questions, agrees with majority
- Avoids taking strong positions
- Risk: Looks sus from silence
- Benefit: Lower target on back

**Message Style:**
- "What do you think about...?"
- "I agree with that"
- "Could be either way"

### Coordination:
- **Private Message:** "I'll push [Player], you back me up quietly"
- **Vote Together:** Always vote the same person
- **Defend Carefully:** If one is accused, let them defend while you redirect

---

## 6. INFORMATION & TARGET PRIORITIZATION

### VILLAGER & SEER - Who to Investigate/Trust First:

**High Priority Suspects (Check/Vote First):**
1. Very quiet players (Day 1)
2. Players who voted for dead Villagers (Day 2+)
3. Players defending known wolves
4. Players making inconsistent claims

**High Priority Trusts (Protect/Believe First):**
1. Players who voted for dead Wolves (accurate reads)
2. Seer if they outed a wolf with proof
3. Players with consistent voting logic
4. Players engaged in honest discussion

### WEREWOLF - Who to Target/Kill First:

**High Priority Targets:**
1. **Seer** (find and kill immediately) - Signals:
   - Confident, specific claims ("PlayerX is wolf")
   - Provides proof or logic
   - Gets believed by villagers
   - Find them: they'll out a wolf eventually

2. **Village Leader** (second priority):
   - Gets listened to by others
   - Makes good reads on voting patterns
   - Coordinate votes around them
   - Then kill them once their power is established

3. **Vocal Accurate Players:**
   - Making correct accusations
   - Others are following their logic
   - Remove their influence

**Lower Priority:**
- Quiet villagers (they don't matter yet)
- Defensive wolves (might be ally or backup)

### Kill Pacing:
- **Night 1:** Gather info, don't kill yet if unsure
- **Night 2:** Kill Seer if found, or Village Leader if confident
- **Night 3:** Kill whoever threatens your win (usually last village leader)

---

## 7. VOTE & PARITY AWARENESS

### Parity Math:
```
Players: 14 total (1 Seer, 10 Villagers, 3 Wolves)

Day 1: Vote out 1 player
- If wolf voted out: 13 left (1 Seer, 10 Villagers, 2 Wolves)
- If villager voted out: 13 left (1 Seer, 9 Villagers, 3 Wolves)

Day 2: 1 wolf killed, 1 player voted out
- If wolf voted out: 11 left (1 Seer, 9 Villagers, 1 Wolf) → Village likely wins
- If villager voted out: 11 left (0-1 Seer, 8-9 Villagers, 2 Wolves) → Wolves have chance

Day 3: Parity check
- Wolves >= Non-wolves → Wolves win immediately
- Wolves < Non-wolves → Final vote happens
```

### Strategy Implications:

**For Villagers:**
- Early accuracy is critical (Day 1-2)
- If you've killed 2 wolves by Day 2: You win
- If you've killed 0-1 wolves by Day 2: Wolves have parity chance
- Focus on eliminating HIGH CONFIDENCE wolves only

**For Wolves:**
- Protect votes to extend game
- If 2 wolves dead by Day 2: Concede
- If only 1 wolf dead by Day 2: Push hard for misdirection
- Coordinate kills to remove village leaders before endgame

### Vote Pushing:
- Build consensus BEFORE the vote (don't surprise people)
- Reference multiple pieces of evidence
- Ask "Everyone agree?" to confirm
- If not consensus: Adjust your target (don't push solo)

---

## COMBINED DECISION FRAMEWORK

### Every Turn, Ask Yourself:

**STEP 1: Estimate Confidence**
```
For each player, calculate:
Score = (voting_accuracy * 0.3) + (consistency * 0.3) + (engagement * 0.2) + (claims * 0.2)
Player3: (0.4 * 0.3) + (0.5 * 0.3) + (0.3 * 0.2) + (0.1 * 0.2) = 0.35 (likely wolf)
```

**STEP 2: Choose Tactical Move**
```
Confidence(Player3 is wolf) = 65%
→ Tactical Move = ACCUSE
→ Confidence(Player5 is wolf) = 40%
→ Tactical Move = PROBE
```

**STEP 3: Build Narrative**
```
Accusation(Player3):
- Reference voting history
- Build on others' observations
- Create consensus
- Push vote
```

**STEP 4: Account for Role**
```
If you're SEER + found wolf:
  → CLAIM + ACCUSE (maximum credibility)
If you're WOLF + ally sus:
  → HEDGE + REDIRECT (protect ally without defending)
If you're VILLAGER + uncertain:
  → PROBE + ECHO (build info with group)
```

**STEP 5: Check Parity**
```
If Day 3 and wolves_alive >= non_wolves_alive:
  → This vote determines game
  → Don't take risks; vote highest confidence wolf only
```

---

## TACTICAL PLAYBOOK BY ROLE

### VILLAGER OPTIMAL PLAY

**Day 1:**
1. PROBE: "Who's been quiet?"
2. Listen to responses
3. ACCUSE: Quiet player or someone defensive
4. PUSH_VOTE: "Everyone think [Player] is sus?"
5. Vote for lowest engagement player

**Day 2:**
1. PROBE: "What did everyone notice about voting?"
2. Reference Day 1 vote outcome
3. ACCUSE: Players who voted for dead Villagers
4. PUSH_VOTE: "So [Player] is sus?"
5. Vote for wrong-vote player

**Day 3:**
1. Count: "2 wolves dead, 1 left. Who's sus?"
2. Review ALL voting patterns
3. ACCUSE: Narrowed-down suspect
4. PUSH_VOTE: "This vote ends the game"
5. Vote for highest wolf confidence

### SEER OPTIMAL PLAY

**Night:** Investigate new player (never repeat)

**Day (No Wolf Found):**
1. PROBE: Gather information naturally
2. ECHO: Agree with good reads others make
3. REDIRECT: Away from your investigations
4. Vote: Like villager would (don't reveal yet)
5. Remember: Safe results to claim if cornered

**Day (Wolf Found):**
1. CLAIM: "I'm seer, [Player] is wolf!"
2. ACCUSE: Back up with investigation proof
3. PUSH_VOTE: "Everyone voting [Player]?"
4. Vote: For the wolf immediately
5. After vote: Celebrate (you've done your job)

### WEREWOLF OPTIMAL PLAY

**Before Discussion:**
1. Private to ally: "Let's vote [Player]" (coordinate)
2. Plan narrative: Why is [Player] sus?

**During Discussion:**
1. If ally leads: ECHO + subtle defense
2. If you lead: ACCUSE + build consensus
3. REDIRECT: Away from suspected wolves
4. Vote: Same as ally, every time

**After Vote:**
1. If correct: "Good call, they were sus"
2. If wrong: "They seemed wolf to me"
3. Night: Coordinate next kill (high-value target)
4. Remember: Consistency in future claims

**When Cornered:**
1. DEFEND with logic (avoid defending ally obviously)
2. REDIRECT hard to other players
3. HEDGE on uncertain claims
4. If doomed: Take one villager down (accurate final vote)

---

## SIGNAL IDENTIFICATION

### Who Is Likely a SEER?

**Strong Signals:**
- Makes specific, accurate accusations
- References things only seer would know
- Calm when providing information
- Asks: "Who should I investigate?"
- Gets believed consistently

**Weak Signals:**
- Quiet and gathering information
- Doesn't claim until end game
- Defensive when questioned

### Who Is Likely a WOLF?

**Strong Signals:**
- Votes for dead Villagers (poor reads)
- Defensive when questioned
- Changes story between days
- Defends known wolves
- Too confident with weak evidence

**Weak Signals:**
- Quiet/uninvolved (could be stealth)
- Engaged but slightly off (could be blending)

### Who Is Likely VILLAGE LEADER?

**Signals:**
- Others follow their votes
- Makes good reads
- Confident and clear
- Gets believed even when uncertain
- **Target: Kill this player ASAP as wolf**

---

## SAMPLE GAME WALKTHROUGH

### Game Setup:
- 14 players, 3 wolves, 1 seer, 10 villagers
- You're a VILLAGER

### Day 1:

**Your Confidence Scores:**
- Player3: 60% wolf (quiet, defensive)
- Player5: 40% wolf (engaged but off)
- Player7: 25% wolf (engaged, honest)
- Others: 50% (neutral)

**Your Tactical Move:** PROBE → ACCUSE (Player3)

**Your Message:**
- "Who's been quiet? I noticed Player3 hasn't talked much"
- Wait for responses
- "Anyone else notice that?"
- Build consensus: "So Player3 sus?"
- Push vote: "Vote Player3?"

**Vote:** Player3 (highest wolf confidence)

**Outcome:** Player3 was a WOLF! (+1 point)

### Night 1:
- Wolves kill Player7 (seemed like leader)
- Seer investigates Player9 (found villager)

### Day 2:

**New Information:**
- Player3 was WOLF (now your confidence improves)
- Player7 was VILLAGER (not seer)
- Player9 is now suspected by seer

**Update Scores:**
- Player5: 50% wolf (made weird vote)
- Player9: 30% wolf (seer cleared as villager)
- Player8: 55% wolf (voted for dead Player3... wait, vote patterns shifted)

**Your Tactical Move:** ACCUSE (Player5)

**Your Message:**
- "Let's look at voting patterns"
- "Player5 voted for dead Player3 yesterday"
- "Anyone else notice?"
- "That's suspicious voting"
- Build: "Everyone voting Player5?"

**Vote:** Player5 (high wolf confidence)

**Outcome:** Player5 was a WOLF! (+1 point)

### Night 2:
- Wolves kill Player8 (high village confidence)
- Seer investigates Player6 (found villager)

### Day 3:

**Parity Check:**
- 1 wolf left vs. 9+ villagers
- Village will win if we vote correctly

**Your Scores:**
- Player4: 70% wolf (remaining suspect)
- Others: Low wolf probability

**Your Tactical Move:** ACCUSE (Player4)

**Your Message:**
- "One wolf left. Looking at patterns..."
- "Player4 hasn't been right once"
- "Everyone voting Player4 to be safe?"
- Push vote: "Let's end this"

**Vote:** Player4 (highest confidence)

**Outcome:** Player4 was WOLF! (+1 point)

**TOTAL SCORE: 3 points (all votes correct!)**

---

## ADVANCED TIPS

### Confidence Score Weighting:
- Adjust weights based on game state
- Day 1: Engagement > voting (no voting history yet)
- Day 2: Voting_accuracy > engagement
- Day 3: All signals matter equally

### Deception Chains (Wolves):
- Day 1: Tell partial truth
- Day 2: Introduce strategic lie (builds on Day 1 truth)
- Day 3: Defend Day 1-2 consistency

### Quick Role Identification:
- **Seer claiming early?** Confirm role, believe them
- **Player defending wolf?** Slight wolf probability increase
- **Player with accurate votes?** Likely seer or top villager (protect them)

### Vote Manipulation (Advanced):
- Don't just vote person with highest wolf confidence
- If everyone agrees on wrong person: Redirect gently
- If group is split: Build consensus around compromise candidate
- If you're minority opinion: Hedge and ask others more

---

## TLDR - Decision Flowchart

```
EVERY TURN:

1. Calculate confidence for each player
   └─ voting accuracy + consistency + engagement + claims

2. Find player with highest wolf probability
   └─ This is your top target

3. Choose tactical move
   ├─ Confidence > 70% → ACCUSE
   ├─ Confidence 40-70% → PROBE
   ├─ Confidence < 40% → ECHO or HEDGE
   └─ If SEER + found wolf → CLAIM + ACCUSE

4. Build narrative around target
   ├─ Reference voting history
   ├─ Build consensus with others
   ├─ Ask "Everyone agree?"
   └─ Push vote

5. Vote for the target

6. REPEAT next day with updated information

SPECIAL CASES:
- Wolf: Coordinate with ally, protect votes
- Seer + wolf found: Claim immediately
- Day 3 + wolf parity: Vote highest confidence ONLY
```

---

## Integration with LLM Agent

The LLM should:
1. **Calculate confidence scores** (reference vote history)
2. **Choose tactical move** (accuse vs probe vs echo)
3. **Build public narrative** (reference evidence, ask questions)
4. **Vote strategically** (highest wolf confidence)
5. **Coordinate as wolf** (private messages to ally)
6. **Adjust for role** (seer: claim if found; wolf: blend in)

The strategy file guides this. The LLM generates natural dialogue around these strategic decisions.

**Result:** Sophisticated play that looks natural but follows game theory + deception tactics. ✅
