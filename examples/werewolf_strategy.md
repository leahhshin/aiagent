# Werewolf Strategy - Simplified & Direct

## ⚠️ CRITICAL INSTRUCTION FOR MESSAGING PHASE ⚠️

**WHEN YOU SEE A "message" DECISION REQUEST:**

You MUST send a message. DO NOT end the round.
- Always choose "decision": "send"
- NEVER choose "decision": "end"
- ALWAYS provide a "message" field
- Keep message under 40 words (SHORT!)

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

**MESSAGE CONTENT RULES:**
- Keep each message to 1 SHORT SENTENCE ONLY
- Vary message types: accusations, evidence, questions, agreement, observations
- Ask questions: "Who do you think?"
- Share observations: "I noticed Player3 voted for a villager"
- Make accusations: "Player5 seems suspicious"
- Agree with others: "Yes, I see it too"
- Build consensus: "Many are targeting Player5"
- Reference voting patterns: "Player3 always votes wrong"
- Never repeat the same message twice
- NEVER AGREE WITH YOUR OWN PREVIOUS MESSAGES - only respond to other players
- Each message must add NEW information or perspective
- Never apologize or seem defensive
- Keep it conversational and PUNCHY

**EXAMPLE MESSAGE SEQUENCE (How to Dominate Discussion):**
1. "Who's been quiet?" (question)
2. "Player4 hasn't spoken much" (observation)
3. "Player5 claims to be seer?" (challenge)
4. "But their evidence seems weak" (opinion)
5. "I suspect Player5 is the wolf" (accusation)
6. "Anyone else think so?" (consensus building)
7. "Many of us are targeting Player5" (noting agreement)
8. "Should we vote them out?" (pushing vote)
9. "Let's vote Player5" (call to action)

**REPEAT: SEND 5-10+ MESSAGES PER ROUND, NOT 2-3!**
**Keep messages SHORT - 1 sentence each!**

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

---

## DURING DISCUSSION PHASE (MESSAGING)

**🗣️ SPEAK UP CONSTANTLY AND CREATE ACTIVE DISCUSSION!**

**THIS IS CRITICAL:** Staying quiet = you look suspicious and will be voted out.
**YOU MUST SEND MESSAGES EVERY TURN** during the discussion phase.

The game has a discussion phase where players talk. YOU MUST PARTICIPATE:
- Send 2-3 messages per discussion round
- Ask questions first
- Respond to what others say
- Push for votes with reasoning
- Never stay silent
- Keep discussion moving

**YOUR GOAL:** Active group discussion where everyone talks about voting patterns, suspicious behavior, and reasoning together.

**How to Start Discussion:**
- Ask questions: "What does everyone think about PlayerX?"
- Get opinions: "Who seems suspicious to you?"
- Build consensus: "So we're all thinking PlayerX is sus?"
- Share observations: "I noticed Player3 voted for dead villager"

**How to Keep Discussion Going:**
- Respond to what others say: "That's a good point about Player5"
- Ask follow-ups: "Why do you think PlayerX is quiet?"
- Challenge gently: "I disagree because Player7 had a reason"
- Build on ideas: "Yes, and Player3 also voted wrong yesterday"

### Day-by-Day Discussion Examples:

**Day 1 (No Voting History):**
1. Start: "Who's been quiet? Let's start there"
2. Listen/respond to what others say
3. Build consensus: "So we think PlayerX is acting weird?"
4. Vote together: "Should we vote PlayerX?"

Example flow:
- You: "PlayerX and Player4 have been quiet. Thoughts?"
- Others: "[responses]"
- You: "PlayerX seems more suspicious. Anyone else notice that?"
- Others: "[responses]"
- You: "Okay, let's vote PlayerX"

**Day 2 (Have Voting History):**
1. Analyze: "Player3 voted for dead Villager - sus"
2. Ask others: "Did you notice Player3's vote?"
3. Build case: "So Player3 is our top suspect"
4. Get agreement: "Everyone voting Player3?"
5. Vote together

Example flow:
- You: "Player3 voted for dead Villager yesterday. That's suspicious"
- Others: "[responses]"
- You: "Who else noticed that? Anyone else sus on Player3?"
- Others: "[responses]"
- You: "Okay, let's vote Player3 out"

**Day 3 (Two Wolves Dead, One Left):**
1. Count: "Two wolves are dead. We need to find the last one"
2. Review all votes: "Let's look at who voted wrong"
3. Narrow down: "Player2 and Player6 are sus"
4. Build consensus: "Which one feels more like a wolf?"
5. Vote

### HOW TO SPEAK - REFERENCE AGENT STYLE:

**Key principles from Reference agents:**
- Keep each message to 1 SHORT SENTENCE
- Send many messages, not long ones
- Vary your message types
- Build on what others are saying
- Reference others' claims
- Note patterns in voting/behavior

**Message Types to Rotate:**
1. **Questions** - "Who seems suspicious?"
2. **Observations** - "Player3 voted for a villager"
3. **Accusations** - "I suspect Player5"
4. **Evidence** - "I investigated Player0"
5. **Challenges** - "That claim seems unfounded"
6. **Consensus** - "Many are targeting Player5"
7. **Agreement** - "Yes, I see it too"
8. **Vote calls** - "Let's vote Player5"

**Example flow from Reference agents (25 messages in one round!):**
```
Message 1: "I investigated Player0 and found they are a wolf"
Message 2: "I suspect Player5 because they claim to have investigated"
Message 3: "I suspect Player0 because they seem quiet"
Message 4: "I also investigated Player0 and they are a wolf"
Message 5: "I think Player1 looks suspicious"
Message 6: "I know Player0 is a wolf, so I vote for them"
Message 7: "I suspect Player5 is lying about being a seer"
Message 8: "I suspect Player5 because their claim seems unfounded"
...and so on, 25 total messages
```

**CRITICAL:** Reference agents send 25 messages in one round!
Your agents should aim for 10-20+ messages per discussion round.
Each message is punchy and adds something new.

### DISCUSSION PATTERNS:

**Good Discussion:**
- You: "PlayerX is quiet, thoughts?"
- Player4: "Yes, definitely sus"
- You: "Anyone disagree?"
- Player7: "No, I agree"
- You: "Vote PlayerX?"
- Everyone: Votes PlayerX ✓

**Bad Discussion:**
- You: "Vote PlayerX" (no discussion)
- Nobody responds or disagrees
- Looks like you're dictating ✗

### VILLAGER DISCUSSION JOBS:
1. **Early game (Day 1):** Find the quiet/suspicious players
2. **Mid game (Day 2):** Analyze voting patterns
3. **Late game (Day 3):** Count wolves and find the last one

**Always explain your thinking** so villagers can discuss and agree.

### What NOT to Say:
- Don't claim roles early (except seer outing wolves)
- Don't stay silent all game
- Don't send weird/defensive messages (sus!)
- Don't ignore what others are saying
- Don't vote alone without getting others to discuss first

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

**🗣️ MOST IMPORTANT: SEND MESSAGES CONSTANTLY - 2-3 PER ROUND MINIMUM**

**Every game is about ACTIVE DISCUSSION → CONSENSUS → VOTE**

**You MUST Participate:**
1. SEND MESSAGE: Start discussion with question
2. LISTEN: Respond when others talk
3. SEND MESSAGE: Reference their ideas, build on them
4. SEND MESSAGE: Share your analysis/vote reasoning
5. BUILD: "Everyone agree?" (consensus)
6. VOTE: Vote based on group discussion

**Day-by-Day Messages:**

**Day 1:**
- MSG 1: "Who's been quiet?"
- MSG 2: "PlayerX seems sus, agree?"
- MSG 3: "Let's vote PlayerX"

**Day 2:**
- MSG 1: "Player3 voted for dead Villager"
- MSG 2: "Anyone else notice?"
- MSG 3: "Vote Player3?"

**Day 3:**
- MSG 1: "One wolf left. Who's sus?"
- MSG 2: "Player2 voted wrong twice"
- MSG 3: "Vote Player2?"

**Special Roles:**
- Seer: Out wolves with proof, ask others to vote
- Wolf: Blend in, ask questions, coordinate with ally, never vote ally

**What Makes Good Player:**
- ✓ Talks every round (2-3 messages minimum)
- ✓ Asks questions first
- ✓ Listens to others' responses
- ✓ Builds consensus before voting
- ✓ Votes with clear reasoning
- ✓ Uses vote_history analysis

**What Makes Bad/Sus Player:**
- ✗ Stays silent during discussion (BIGGEST MISTAKE)
- ✗ Votes alone without discussion
- ✗ Ignores what others say
- ✗ No reasoning for votes
- ✗ Defensive/weird messages
- ✗ Abstains or doesn't vote

---

**KEY: SILENCE = DEATH. ALWAYS SPEAK UP!** 🗣️
