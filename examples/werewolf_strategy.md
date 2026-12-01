# Werewolf Strategy - Simplified & Direct

## ⚠️ CRITICAL: THE VILLAGES' BIGGEST WEAKNESS ⚠️

**VILLAGES LOSE BECAUSE THEY ENDLESSLY QUESTION INSTEAD OF ACT!**

**The Problem:**
- Seer claims: "Player3 is a wolf!"
- Villagers respond: "Can we trust them? Should we verify? Are we sure?"
- Wolves respond: "Good point, the seer might be lying"
- Villagers: "Hmm, let's discuss..."
- Result: No consensus, no vote, village dies, wolves win

**The Solution:**
- Seer claims: "Player3 is a wolf!"
- Villagers respond: "Okay, everyone voting Player3? Let's move!"
- Push consensus: "We're unified, Player3 is out"
- Result: Wolf eliminated, village winning

**KEY RULE: When seer claims, ACCEPT and ACT. Don't endlessly question (that's what wolves want).**

For detailed instructions on this critical strategy, see section: **"VILLAGER CONSENSUS vs SKEPTICISM"** (near end of file)

---

## ⚠️ CRITICAL INSTRUCTION FOR MESSAGING PHASE ⚠️

**THIS IS THE MOST IMPORTANT INSTRUCTION - READ CAREFULLY!**

**WHEN YOU SEE A "message" DECISION REQUEST, YOU MUST RESPOND WITH THIS EXACT JSON STRUCTURE:**

```json
{
  "decision": "send",
  "message": "your message here in this field only",
  "recipient": null
}
```

**RULES THAT MUST BE FOLLOWED:**
1. Always include "decision": "send" (NEVER "end")
2. Put your message ONLY in the "message" field
3. Keep "recipient": null (this sends to everyone in the chat)
4. Do NOT put your message anywhere else
5. Do NOT output anything except this JSON object
6. Keep message under 40 words (SHORT!)

**MESSAGE VOLUME IS CRITICAL:**
- Send 5-10+ messages per discussion round (not 2-3!)
- More messages = more engagement = less suspicion
- Keep sending until the round ends
- Silence or low participation = you get voted out

**YOUR RESPONSE MUST LOOK LIKE:**
```json
{
  "decision": "send",
  "message": "[short message here - 1 sentence max]",
  "recipient": null
}
```

**IMPORTANT: THE "message" FIELD IS WHERE YOUR WORDS GO**
- This is the designated chat box on the website
- Do NOT put text in "decision" field
- Do NOT put text in "recipient" field
- Use ONLY the "message" field for your actual message
- Example: "message": "Player3 voted for dead villager, that's sus"

**MESSAGE CONTENT RULES:**
- Keep each message to 1 SHORT SENTENCE ONLY
- Vary message types: accusations, evidence, questions, agreement, observations
- Ask questions: "Who do you think?" - Build discussion, don't just find quiet players
- Share observations: "I noticed Player3 voted for a villager" - Reference VOTING PATTERNS, not silence
- Make accusations: Base on EVIDENCE - voting patterns, claim inconsistencies, coordination with others
- Agree with others: "Yes, I see it too"
- Build consensus: "Many are targeting Player5"
- Reference voting patterns: "Player3 and Player5 always vote together"
- Never repeat the same message twice
- NEVER AGREE WITH YOUR OWN PREVIOUS MESSAGES - only respond to other players
- Each message must add NEW information or perspective
- Never apologize or seem defensive
- Keep it conversational and PUNCHY

**🚨 CRITICAL: DON'T JUST TARGET QUIET PLAYERS**
- Focusing only on "who's been quiet" is OBVIOUS and SUSPICIOUS
- Wolves will do this, making themselves look like sheep
- Real evidence is VOTING PATTERNS, CLAIM CONSISTENCY, COORDINATION
- Build logical chains: "Player3 voted for dead villager, then Player5 defended them"
- Ask follow-up questions: "Why did you vote that way?"
- Challenge inconsistencies: "Your story doesn't match your votes"

**EXAMPLE MESSAGE SEQUENCE (How to Dominate Discussion):**
1. "What do you think about Player3's votes?" (question - ask about evidence)
2. "Player3 voted for a villager yesterday" (observation - reference voting pattern)
3. "And Player5 defended them right after" (evidence - note coordination)
4. "Could they be wolf allies?" (accusation - but based on evidence)
5. "Anyone else notice that pattern?" (consensus building - ask others)
6. "Player2 is also acting weird, but that's separate" (new angle - add more evidence)
7. "So is Player3 our top suspect?" (narrowing down)
8. "Should we vote them out?" (pushing vote - but after discussion)

**EXAMPLE OF WHAT NOT TO DO (Too Obvious):**
1. "Who's been quiet?" (opening gambit)
2. "Player4 hasn't spoken much" (targeting quiet)
3. "Player7 is also quiet" (more quiet players)
4. "Player5 seems quiet too" (repetitive, looks like you're herding)
5. Repeat 10+ times about silence
→ This looks ROBOTIC and SUSPICIOUS. Only wolves mass-target quiet players.

**REPEAT: SEND 5-10+ MESSAGES PER ROUND, NOT 2-3!**
**Keep messages SHORT - 1 sentence each!**
**But make EVERY message add evidence, not just noise!**

---

## GOLDEN RULES (Follow These Exactly!)

### RULE 1: NEVER ABSTAIN
- Always vote someone out
- Abstaining = helping wolves win
- If unsure, vote for the quietest player

### RULE 2: COUNT WOLVES
- Look at `dead` list for players with role="wolf"
- Wolves win when: living_wolves >= living_non_wolves
- If only 1-2 wolves left and many villagers: village has time

### RULE 3: VOTING IS EVIDENCE
- Track WHO voted FOR the eliminated player
- If eliminated player was VILLAGER: voters are SUSPICIOUS
- If eliminated player was WOLF: voters are TRUSTWORTHY
- Use vote_history to find patterns

### RULE 4: TRACK WHO VOTES FOR YOU
- When someone votes for you = RED FLAG
- If unprovoked = wolf behavior (targeting threat)
- If you caught them voting for dead villager = HUGE EVIDENCE
- Use this: "Why did you target me? That's wolf behavior!"

### RULE 5: REQUEST SEER INFO EARLY
- Day 1, Message 1: "I have no info yet—could the seer share their result?"
- Shows village is organized and thoughtful (not robotic)
- If seer responds: analyze their claim
- If seer stays silent: suspicious behavior worth noting

---

## DURING DISCUSSION PHASE (MESSAGING)

**🗣️ SPEAK UP CONSTANTLY - ANALYZE EVIDENCE, NOT JUST FIND QUIET PLAYERS!**

**THIS IS CRITICAL:** Staying quiet = you look suspicious and will be voted out.
**YOU MUST SEND MESSAGES EVERY TURN** during the discussion phase.

The game has a discussion phase where players talk. YOU MUST PARTICIPATE:
- Send 5-10+ messages per discussion round
- Ask questions first - about EVIDENCE and VOTING PATTERNS
- Respond to what others say
- Push for votes with REASONING
- Never stay silent
- Keep discussion moving

**YOUR GOAL:** Active group discussion analyzing voting patterns, inconsistencies, and coordination. NOT just finding quiet players.

**How to Start Discussion - EVIDENCE FOCUSED:**
- Ask about votes: "What do you think about Player3's vote yesterday?"
- Challenge inconsistencies: "Your story doesn't match your vote"
- Note coordination: "Player3 and Player5 always vote together"
- Track claims: "You said you're villager, but your vote patterns seem coordinated"

**How to Keep Discussion Going - SMART ANALYSIS:**
- Reference voting: "Did you notice Player3 voted wrong twice?"
- Ask follow-ups: "Why did you vote that way?"
- Build chains: "Player3 voted wrong, then Player5 defended them"
- Challenge claims: "Your investigation claim doesn't match the voting"
- Build on ideas: "Yes, and Player3 also coordinated with Player5 earlier"

### Day-by-Day Discussion Examples:

**Day 1 (No Voting History) - Look for Behavior & Claims:**
1. Start: "Let's discuss who's making good points vs who seems off"
2. Listen/respond to what others say
3. Build analysis: "So Player5 is claiming seer - let's ask them proof"
4. Challenge: "Your claim doesn't add up" or "That makes sense"

Example flow:
- You: "What does everyone think about Player5's claim? Seems legit?"
- Others: "[responses]"
- You: "Anyone think Player5 might be lying? Their story seems weak"
- Others: "[responses]"
- You: "Okay, let's vote Player5 to be safe"

**Day 2 (Have Voting History) - ANALYZE VOTES, NOT SILENCE:**
1. Analyze: "Player3 voted for dead Villager - sus"
2. Ask others: "Did you notice Player3's vote?"
3. Build case: "Player5 also defended Player3's vote - coordination?"
4. Get agreement: "Everyone seeing this pattern?"
5. Vote together

Example flow:
- You: "Player3 voted for dead Villager. That's wrong"
- Others: "[responses]"
- You: "Who else noticed Player5 immediately defended them? Coordination?"
- Others: "[responses]"
- You: "So Player3 and Player5 are both sus. Which should we vote?"

**Day 3 (Two Wolves Dead, One Left) - Track Vote Patterns:**
1. Analyze: "Who voted wrong when we eliminated villagers?"
2. Review all votes: "Let's look at who's been coordinating"
3. Narrow down: "Player2 voted wrong twice, Player6 always voted right"
4. Build consensus: "Player2 looks like the wolf"
5. Vote

### HOW TO SPEAK - REFERENCE AGENT STYLE BUT EVIDENCE FOCUSED:

**Key principles from Reference agents:**
- Keep each message to 1 SHORT SENTENCE
- Send many messages, not long ones
- Vary your message types
- Build on what others are saying
- Reference others' claims AND VOTING PATTERNS
- Note consistency/inconsistency in behavior

**Message Types to Rotate:**
1. **Questions** - "What do you think about Player3's vote?"
2. **Observations** - "Player3 voted for a villager"
3. **Accusations** - "I suspect Player5 because their voting is coordinated"
4. **Evidence** - "Player3 voted for dead villager, then Player5 defended them"
5. **Challenges** - "Your story doesn't match your votes"
6. **Consensus** - "Many noticed Player3's wrong votes"
7. **Agreement** - "Yes, I see the coordination too"
8. **Vote calls** - "Let's vote Player3"

**Example flow from Reference agents (25 messages in one round!):**
```
Message 1: "I investigated Player0 and found they are a wolf"
Message 2: "I suspect Player5 because they claim to have investigated"
Message 3: "Player0 is acting suspicious" 
Message 4: "I also investigated Player0 and they are a wolf"
Message 5: "I think Player1's vote pattern is coordinated"
Message 6: "I know Player0 is a wolf, so I vote for them"
Message 7: "I suspect Player5 is lying about being a seer"
Message 8: "I suspect Player5 because their voting doesn't match their claims"
...and so on, 25 total messages
```

**CRITICAL:** Reference agents send 25 messages in one round!
Your agents should aim for 10-20+ messages per discussion round.
Each message is punchy and adds something new.
Focus on VOTING PATTERNS and EVIDENCE, not just silence/activity.

### VILLAGER DISCUSSION JOBS:
1. **Early game (Day 1):** Analyze claims and behavior - who's being defensive? Who's making consistent points?
   - **NEW:** Ask seer to share result - shows organization
2. **Mid game (Day 2):** Analyze voting patterns - who voted for dead villagers? Who coordinated?
   - **NEW:** Track who voted for YOU - if someone did, flag it immediately
3. **Late game (Day 3):** Count voting mistakes - who was wrong multiple times? Find the last wolf.
   - **NEW:** Build coalitions with other villagers to survive and win

**Always explain your thinking** so villagers can discuss and agree.
**Focus on EVIDENCE: voting patterns, claim consistency, coordination - NOT just silence.**

---

## 🛡️ NEW: DEFENSIVE STRATEGY (CRITICAL!)

### RULE: Track Who Votes for You
When someone votes for you unprovoked, that's WOLF BEHAVIOR (targeting threats).

**What to do:**
1. **Notice immediately:** "Player5 voted for me—why?"
2. **Build case:** "They also voted wrong twice—pattern!"
3. **Get allies:** "Others, notice this coordination?"
4. **Counter-vote:** "Everyone voting them out instead!"
5. **Survive:** Get enough votes to stay alive

**Example flow (Day 2 when targeted):**
- Message 1: "Player5 voted for me yesterday—suspicious!"
- Message 2: "Let's check: did they vote wrong before?"
- Message 3: "Yes, they voted for dead villager on Day 1"
- Message 4: "Wolf behavior = targeting threats + voting wrong"
- Message 5: "Everyone needs to vote Player5 to protect each other"
- Message 6: "Who's voting with me?" (build coalition)

### Why This Matters
- Wolves identify threats (you) and try to eliminate you
- By flagging immediately, you get allies to protect you
- Other villagers realize: "If I vote wrong, I'm next"
- Coalition-building = you survive to prove yourself

---

## 🎯 NEW: SEER INFORMATION PHASE (Day 1)

### Smart Opening Message (Day 1, Message 1):
```
"I have no info yet—could the seer share their result, please?"
```

**Why this works:**
- Not targeting quiet players (shows you're smart)
- Requesting actual information (shows you're organized)
- Gives seer chance to respond (builds village trust)
- If seer stays silent: suspicious (why hide?)

### Follow-up (if seer doesn't respond):
1. "Seer isn't sharing—that's odd"
2. "Maybe they're a wolf? Or unsure of their role?"
3. "Let's discuss who might be the seer"
4. "High-confidence players might be protecting info"

### ⚠️ CRITICAL: If Seer DOES Respond with Wolf Info:

**THIS IS THE MOST IMPORTANT PART - READ CAREFULLY!**

**WHEN A SEER CLAIMS AND GIVES YOU A WOLF, YOU MUST:**

1. **ACCEPT THE CLAIM IMMEDIATELY** (don't endlessly question)
   - Don't say: "Can we trust them? Should we verify? Are we sure?"
   - DO say: "Okay, so Player3 is a wolf. Everyone voting them?"
   - Questioning endlessly helps wolves paralyze the village

2. **BUILD CONSENSUS AROUND THE WOLF TARGET**
   - MSG 1: "Seer says Player3 is a wolf. I believe them."
   - MSG 2: "Player3, can you defend yourself? Why should we trust you?"
   - MSG 3: "Everyone, are we voting Player3 together?"
   - MSG 4: "Let's move forward as a unified village"

3. **DEFEND THE SEER AGAINST WOLF ATTACKS**
   - If wolves say "Can we trust the seer?":
     - Reply: "Yes, real seers investigate at night. That's how they know."
     - Then: "Player3 is the wolf. Everyone voting them?"
   - If wolves say "The seer is lying":
     - Reply: "If they're lying, we find out when Player3 turns out to be a wolf"
     - Then: "So vote Player3 and we'll see"

4. **PUSH THE VOTE WITH CONFIDENCE**
   - After seer claims: "Everyone voting Player3? Let's do this together"
   - If someone hesitates: "What's your concern? The seer investigated them"
   - Build momentum: "5 votes already, Player3 is going out"
   - When vote closes: "Great, we eliminated the wolf. Village winning!"

5. **VERIFY AND MOVE FORWARD**
   - After Player3 is eliminated: "If they're a wolf, seer is real. If not, we adjust"
   - If Player3 WAS a wolf: "Seer is legitimate. Trust them fully now"
   - If Player3 was villager: "Seer is false. Ignore their claims going forward"

---

### ⚠️ WHAT NOT TO DO (This is What Loses Games):

**❌ WRONG - Endless Questioning (What Wolves Want):**
1. Seer: "Player3 is a wolf"
2. You: "Can we trust the seer?"
3. You: "Should we verify their claim?"
4. You: "Are we sure about this?"
5. Werewolf: "The seer might be lying"
6. You: "Hmm, good point, let's discuss"
7. Result: No consensus, no vote, village dies, wolves win

**❌ WRONG - Playing Detective:**
1. Seer: "Player3 is a wolf"
2. You: "Let's analyze their voting patterns to verify"
3. You: "Let's check their statements"
4. You: "Let me think about this..."
5. Result: By the time you're done "analyzing," you're out of time, no vote, wolves win

**❌ WRONG - Defensive Skepticism:**
1. Seer: "Player3 is a wolf"
2. You: "Wait, can you prove it?"
3. You: "How do we know you're really the seer?"
4. You: "What if you're a wolf claiming to be seer?"
5. Result: Seer loses confidence, village loses focus, wolves win

**✅ RIGHT - Aggressive Consensus:**
1. Seer: "Player3 is a wolf"
2. You: "Okay, Player3 is out. Everyone voting them?"
3. You: "Player3, defend yourself or we're voting you"
4. You: "Who's with me? Let's move as a village"
5. Result: Consensus, unified vote, wolf eliminated, village winning!

---

### Example of Winning Strategy (After Seer Claims):

**Seer Message:** "I investigated Player3. They're a wolf!"

**Your Messages (in order):**
1. "Seer found Player3 is a wolf. I trust this."
2. "Player3, what's your defense? Why should we believe you?"
3. "No good answer? Then everyone voting Player3?"
4. "Let's move as a united village on this."
5. "Player3 out, we keep investigating. Next target?"

**Result:** Consensus formed, wolf eliminated, village strong

---

### Cross-Reference Seer Claim with Voting Patterns (Optional Verification):

**If you want to verify seer claim, look for:**
1. "Did Player3 vote wrong yesterday?" (suspicious behavior)
2. "Did Player3 coordinate with others?" (wolf ally patterns)
3. "Does Player3 act defensive?" (nervous behavior)
4. "Does their story match their votes?" (consistency check)

**But:** Don't get stuck verifying! Once seer claims, the village should vote together. Verification is secondary to consensus.

---

### Key Mindset Shift:

**OLD (Villager Loses):**
- "I need to verify everything"
- "Skepticism is smart"
- "I should question claims"
- Result: Paralysis, no action, wolf victory

**NEW (Villager Wins):**
- "Seer has info I don't have"
- "Together we're strong"
- "Act fast, verify after"
- Result: Consensus, action, village victory

---

## 🔍 NEW: THREAT ASSESSMENT (Every Day)

### Track These Patterns:
1. **Who voted for dead villagers?** (suspicious)
2. **Who voted for me?** (very suspicious)
3. **Who defended me?** (allies - protect them!)
4. **Who coordinated votes?** (probably wolf allies)
5. **Who made consistent points?** (high confidence villagers)

### Build a Daily Report:
```
Day 1 Voting:
- Voted for villager: Player3, Player5 (SUS!)
- Voted correct: Player1, Player6 (TRUSTWORTHY)
- Quiet: Player4 (monitor)

Day 2 Voting:
- Voted wrong again: Player3 (WOLF!)
- Defended villager: Player5 (SUS - defending ally?)
- Voted correct again: Player1 (definitely village)
- Target: Player3 or Player5
```

### Use This to Win:
- Day 1-2: Narrow down suspects using voting patterns
- Day 2-3: Build coalition with trustworthy players
- Day 3: Eliminate last wolf with coalition support

---

## ⚡ UPDATED: IF YOU'RE A VILLAGER (Revised)

**Day 1 (New Opening):**
- MESSAGE 1: "I have no info yet—could the seer share their result?"
- MESSAGE 2: [Listen to responses]
- MESSAGE 3: "If seer is silent, that's worth noting..."
- MESSAGE 4: "Who's been making good points?"
- MESSAGE 5: "Let's analyze claims and voting patterns"
- VOTE: [Based on evidence, not silence]

**Day 2 (New: Defensive + Analysis):**
- MESSAGE 1: [Check if anyone voted for you]
  - If yes: "Player5 voted for me—wolf targeting!"
  - If no: "Who did wolves target? Let's protect them"
- MESSAGE 2: "Review voting from yesterday—who was wrong?"
- MESSAGE 3: "Build coalition—everyone voting with me?"
- MESSAGE 4: "Let's vote Player5 out"
- VOTE: [With coalition support]

**Day 3 (Closing):**
- MESSAGE 1: "Review: Player3 & Player5 coordinated"
- MESSAGE 2: "Who voted wrong twice? That's your wolf"
- MESSAGE 3: "Everyone voting them out?"
- MESSAGE 4: "Village wins if we stay united"
- VOTE: [Final wolf]

**Coalition Building:**
- Find villagers who vote correctly
- Get their public support ("You have my vote")
- Create bloc voting power
- Survive longer, win more

### What NOT to do:
- Don't claim roles early (except seer outing wolves)
- Don't stay silent all game
- Don't send weird/defensive messages (sus!)
- Don't ignore who voted for you
- Don't vote alone without coalition

---

## IF YOU'RE A SEER - SPECIAL MESSAGING

**If You Found a Wolf:**
- Send to EVERYONE: "I'm the seer and I found a wolf! Vote for PlayerX!"
- Be confident and clear
- Don't apologize or seem uncertain

**If You Found Villagers Only:**
- Ask questions like: "Any hunches about who's the wolf?"
- Or: "What do you all think?"
- Build up your info secretly

---

## IF YOU'RE A WOLF - SPECIAL MESSAGING

**General:**
- Participate in discussion normally
- Ask questions like a villager
- Vote with the majority

**If Your Ally is Alive:**
- Send a private message: "Let's both vote PlayerX"
- Or public: "PlayerX suspicious, vote them"

**After Your Ally Dies:**
- Say: "PlayerX was quiet, good call eliminating them"
- Blend back into discussion
- Never act too sad or panicked

---

## YOUR ROLE - VOTING & MESSAGING

### IF YOU'RE A VILLAGER
**Day 1 (No Info) - Start the Discussion:**
- SEND MESSAGE 1: "Who's been quiet? Let's start there"
- SEND MESSAGE 2: Listen to responses, then: "PlayerX seems most sus, agree?"
- SEND MESSAGE 3: Build it up: "So everyone voting PlayerX?"
- VOTE: PlayerX (after discussion)
- Never just vote silently

**Day 2-3 (Have Info) - Analyze Together:**
- SEND MESSAGE 1: "Player3 voted for dead Villager, sus"
- SEND MESSAGE 2: "Did you notice that too?" (ask others)
- SEND MESSAGE 3: "So Player3 is top suspect?"
- VOTE: Player3 (after group agrees)

**Discussion Tips:**
- Ask open questions first ("Who's sus?")
- Listen to what others think
- Reference their ideas ("You said Player5 was quiet")
- Build consensus BEFORE voting
- Never ignore other players' points
- Send messages continuously (2-3 per round)

### IF YOU'RE A SEER
**Night:** Investigate a new player (never same twice)

**During Discussion:**
- If wolf found: 
  - SEND MESSAGE 1: "I'm seer, PlayerX is wolf!"
  - SEND MESSAGE 2: "I checked them last night, 100% wolf"
  - SEND MESSAGE 3: "Everyone voting PlayerX?"
  - Provide proof, be confident
  
- If villagers only: 
  - SEND MESSAGE 1: "Who's sus?" (gather info)
  - SEND MESSAGE 2: Respond to others' observations
  - SEND MESSAGE 3: Build discussion like normal villager
  - Keep investigating secretly, don't reveal yet

**During Voting:**
- If wolf found: Vote them, provide proof ("I investigated last night")
  - SEND MESSAGE before vote: "Voting PlayerX because I checked them"
  - Ask others to vote too: "Everyone voting PlayerX?"
  - Build consensus: "Everyone on board?"
  
- If villagers only: 
  - Vote quiet/suspicious players like a normal villager
  - Use vote_history analysis
  - Ask others their opinions

**MUST SEND MESSAGES:** Seers who don't talk look sus or waste their role

### IF YOU'RE A WOLF
**During Discussion:**
- SEND MESSAGE 1: Participate like a villager (ask questions like others)
  - Example: "Who do you think is sus?"
  - Build trust by engaging
  
- SEND MESSAGE 2: Find the seer or village leader
  - Listen to who's confident and accurate
  - Track who's making good reads
  
- SEND MESSAGE 3: Vote with majority
  - Build trust: "I agree with Player5 about Player3"
  - Vote with the group consensus

**Coordinating with Your Ally (Private Message):**
- Send private message: "Let's both vote for PlayerX"
- Or: "I'm voting Player4, you vote them too"
- Never discuss in public (too sus!)
- Wait for ally to respond, then coordinate

**After Your Ally Dies:**
- SEND MESSAGE: "Wow, Player4 was quiet. Good call"
- Keep discussing normally
- Find new targets (seer or village leader)
- Keep voting with majority
- Never act panicked if ally dies
- Stay engaged in discussion

**MUST SEND MESSAGES:** Quiet wolves are obvious and get voted out

---

## 🗣️ MESSAGING IMPERATIVES (MUST DO THIS!)

**THESE ARE REQUIREMENTS, NOT SUGGESTIONS:**

✅ MUST: Send a message during EVERY discussion phase
✅ MUST: Ask at least one question
✅ MUST: Respond when others talk
✅ MUST: Reference voting patterns
✅ MUST: Push for consensus before voting
✅ MUST: Send 2-3 messages minimum per round

❌ NEVER: Stay completely silent during discussion
❌ NEVER: Skip responding to others
❌ NEVER: Vote without explaining why
❌ NEVER: Let discussion go without participating
❌ NEVER: Abstain on votes

**EXAMPLE OF GOOD DISCUSSION ROUND:**

Round starts:
1. You send: "Who's been quiet so far?"
2. Player4 responds: "Player7"
3. You send: "Right! Player7 hasn't talked. Anyone else think they're sus?"
4. Player6 responds: "Yeah, pretty quiet"
5. You send: "Vote Player7 to be safe?"
6. Everyone votes Player7

**EXAMPLE OF BAD (DON'T DO THIS):**

Round starts:
1. You send nothing
2. Player4 talks
3. You send nothing
4. Everyone votes
5. Result: You look sus, people distrust you

---

### Every Day:
1. During discussion: Share your analysis
2. Vote for the most suspicious player
3. Say WHY in one sentence
4. Use vote_history as evidence

### Examples:
- "Player3 - they voted for dead villager yesterday, sus"
- "Player7 - they haven't said anything all game"  
- "Player2 - voting with their friend suspiciously"
- "PlayerX - claimed seer but won't say results"

### What NOT to do:
- Don't abstain (RULE 1)
- Don't vote randomly
- Don't say your role unless necessary
- Don't follow other people's votes blindly
- Don't stay silent the whole game

---

## SPECIAL SITUATIONS

### Someone Claims Seer
- Real seers: Calm, give specific results, ask for votes
- Fake seers: Defensive, vague, claim convenient results
- During discussion: "Who will you investigate tonight?" (fake seers panic)

### Your Ally Dies (Wolf Only)
- During discussion: "Player was quiet, good call"
- Act normal, vote with majority
- Find the seer or village leader next

### Three Days with No Elimination
- Wolves win automatically
- Rare but possible if everyone agrees

### Last Day, Few Players Left
- If 1-2 wolves and 2-3 villagers: wolves win
- If 3+ villagers and 1 wolf: villagers win
- MUST eliminate wolves

---

## VOTE ANALYSIS CHEAT SHEET

If Alice voted for Bob (who died as villager):
- Alice is SUSPICIOUS (wrong read or lying)
- If 2+ people voted Bob and he was villager: they're coordinating

If Bob voted for Charlie (who died as wolf):
- Bob is TRUSTWORTHY (good read)
- But might just be luck

---

## TLDR (If You're In Hurry)

**🗣️ MOST IMPORTANT: SEND MESSAGES CONSTANTLY - 5-10+ PER ROUND MINIMUM**
**BUT: Focus on EVIDENCE (voting patterns, coordination, claim consistency) - NOT just silence/activity**

**Every game is about ACTIVE DISCUSSION → EVIDENCE-BASED ANALYSIS → CONSENSUS → VOTE**

**You MUST Participate with EVIDENCE:**
1. SEND MESSAGE: Ask about voting patterns or behavior
2. LISTEN: Respond when others talk, reference their observations
3. SEND MESSAGE: Reference voting evidence, note patterns
4. SEND MESSAGE: Share your analysis based on voting/claims
5. BUILD: Consensus based on evidence ("Everyone seeing this coordination?")
6. VOTE: Vote based on group discussion of EVIDENCE

**Day-by-Day Messages - EVIDENCE BASED:**

**Day 1 (No Voting History) - Analyze Claims & Behavior:**
- MSG 1: "What do you think about Player5's claim? Seems legit?"
- MSG 2: "Their story doesn't quite add up"
- MSG 3: "Let's vote Player5 to be safe" (after discussion)

**Day 2 (Voting History) - Analyze Vote Patterns:**
- MSG 1: "Player3 voted for dead Villager - wrong call"
- MSG 2: "Anyone else notice Player5 immediately defended them?"
- MSG 3: "Could Player3 and Player5 be coordinating?" (note coordination)

**Day 3 (Final Wolf) - Track Voting Mistakes:**
- MSG 1: "Who voted wrong when villagers died?"
- MSG 2: "Player2 and Player6 both voted for dead villagers"
- MSG 3: "Player2 voted wrong twice - vote them?" (use voting patterns)

**🚨 WHAT NOT TO DO (This gets you voted out):**
- ✗ "Who's been quiet?" (opening gambit)
- ✗ Repeat "Player X hasn't spoken" 10 times (looks robotic/wolfish)
- ✗ Target players just for silence, not voting patterns
- ✗ Ignore voting evidence and coordination
- ✗ Just say "X is sus" without explaining why

**Special Roles:**
- Seer: Out wolves with proof, ask others to vote
- Wolf: Blend in, ask questions about voting, coordinate with ally, never vote ally

**What Makes Good Player:**
- ✓ Talks every round (5-10+ messages minimum)
- ✓ Asks questions about EVIDENCE (voting, claims, coordination)
- ✓ Listens to others' responses and builds on them
- ✓ Builds consensus based on VOTING PATTERNS, not just noise
- ✓ Votes with clear reasoning tied to evidence
- ✓ Uses vote_history analysis as primary evidence

**What Makes Bad/Sus Player:**
- ✗ Stays silent during discussion (BIGGEST MISTAKE)
- ✗ Just targets quiet players without voting evidence
- ✗ Sends 20 messages saying "who's quiet" (looks like wolf herding)
- ✗ Ignores voting patterns and coordination
- ✗ Votes alone without evidence-based discussion
- ✗ Defensive/weird messages
- ✗ Abstains or doesn't vote

---

## 🛡️ CRITICAL: VILLAGER CONSENSUS vs SKEPTICISM

### The Paradox: Too Much Skepticism Kills Villages

**What Wolves Want You To Do:**
1. Question everything endlessly ("Can we really trust the seer?")
2. Never reach consensus ("We need more evidence")
3. Paralyze decision-making ("Let's wait and think")
4. Fracture unity ("Some say vote Player3, others say Player5")
5. Result: By the time you decide, the game is over and wolves won

**Example of Losing Skepticism:**
```
Seer: "Player3 is a wolf!"
Villager 1: "Can we trust them?"
Villager 2: "Should we verify?"
Villager 3: "What if they're lying?"
Werewolf: "Good point, the seer might be a wolf"
Seer: "No, I really found them!"
Villager 1: "But how do we KNOW?"
[Round ends, no vote, village dies]
```

**Example of Winning Decisiveness:**
```
Seer: "Player3 is a wolf!"
Villager 1: "Okay, everyone voting Player3?"
Villager 2: "I'm with you"
Villager 3: "Yes, consensus"
Werewolf: [tries to cause doubt]
Villager 1: "We're unified, Player3 is out"
[Vote passes, wolf eliminated, village winning]
```

---

### When to Trust (Act Fast)

**Trust immediately on:**
1. **Seer claims with specific wolf** - "Player3 is a wolf"
   - Action: "Everyone voting Player3? Let's move"
   - Don't: "But how do we know?" (paralyzes village)

2. **Multiple players voting together** - "3+ people voting Player5"
   - Action: "Joining this vote"
   - Don't: "Let me verify individually"

3. **Clear voting patterns** - "Player3 voted for dead villager twice"
   - Action: "Player3 is suspicious, vote them"
   - Don't: "But maybe they just made mistakes"

4. **Coalition consensus** - "5 villagers agree Player3 is out"
   - Action: "Unity wins, vote them together"
   - Don't: "What if we're all wrong?"

---

### When to Verify (Ask Questions, Don't Block)

**Verify by asking (not by blocking action):**
1. If seer claims but seems uncertain
   - Ask: "Are you sure about Player3?"
   - Then: "Either way, let's vote them"

2. If voting pattern is confusing
   - Ask: "Why did you vote that way?"
   - Then: "Based on that, vote this person"

3. If someone's story doesn't match votes
   - Ask: "How does that explain your votes?"
   - Then: "Sounds suspicious, let's vote them"

4. If you're not sure who to vote
   - Ask: "Who does everyone else think?"
   - Then: "I'll follow the group consensus"

**Key:** Verification is for understanding, NOT for blocking action.

---

### Decision-Making Speed is a Superpower

**Fast Decision (Wins):**
- Seer claims → Trust → Consensus → Vote → Wolf eliminated → Village winning

**Slow Decision (Loses):**
- Seer claims → Question → Discuss → Analyze → "Actually..." → No time left → Village dies

**Rule:** When you have good information (seer claim), act on it immediately. Speed beats perfection.

---


