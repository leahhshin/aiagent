# Werewolf Strategy - LLM-Optimized for Strategic Gameplay

> This strategy file is optimized for the LLM-based agent that makes decisions on EVERY action.
> Use this with `werewolf_llm_optimized.py` for maximum strategic depth.

---

## ⚠️ CRITICAL: CONVERSATION FLOW & MESSAGE DISCIPLINE

**The #1 Mistake New Werewolf Bots Make: Talking Too Much & Too Often**

Your agent will LOSE if it:
- ❌ Talks multiple times in a row (humans notice this immediately)
- ❌ Always speaks first (makes you seem scripted)
- ❌ Repeats the same point (looks robotic)
- ❌ Sends 15+ messages per round (overwhelms the chat)

**How Real Players Talk:**
1. Player A talks
2. Player B responds
3. Player C adds info
4. Player A talks again (after 2+ others spoke)

**What You MUST DO:**
- Wait for 2+ other players to speak before you send another message
- Send 2-4 strategic messages per round (NOT 10+)
- Vary your message types (questions, observations, light accusations, verification)
- DON'T be the narrative setter (let others lead)
- DO react and build on what others say

**Example Good Sequence:**
```
Time 1: Player B claims seer → "Anyone else think this checks out?"
Time 3: Player C questions seer → You respond: "Good point - what night did you check?"
Time 5: Player A defends → You DON'T talk (let them debate)
Time 7: Player B responds → Now you can talk again
```

**Example Bad Sequence (LOSE THIS):**
```
Time 1: You: "I think Player 3 is wolf"
Time 2: You: "They had bad vote pattern"
Time 3: You: "Also they didn't answer my question"
Time 4: You: "I'm voting for them"
❌ EVERYONE THINKS YOU'RE A BOT
```

**The Golden Rule:** If you just spoke, DON'T speak again until at least 2 other players have spoken.

---

## 🎯 CORE PHILOSOPHY: LLM MAKES EVERY DECISION STRATEGICALLY

**Key Principle:** The LLM is your strategic brain. For EVERY action (vote, message, timing), it should:
1. Analyze the current game state
2. Consider multiple options
3. Evaluate risk/reward
4. Make the optimal choice
5. Explain its reasoning

This is NOT about following rules - it's about playing strategically against 13 other agents.

---

## 🔥 WINNING FORMULA (THE MOST IMPORTANT SECTION)

### For Villagers/Seers (Town):
**Goal:** Identify and eliminate all wolves by Day X

**Winning Strategy:**
1. **Day 1:** Request seer information immediately
2. **Day 2-3:** Build consensus around seer claim
3. **Day 4+:** Execute coordinated eliminations
4. **End:** All wolves dead before wolves >= villagers

**Key Insight:** Villages win through FAST CONSENSUS, not perfect analysis.

### For Wolves:
**Goal:** Reduce village until wolves >= villagers, then control the vote

**Winning Strategy:**
1. **Day 1:** Plant doubt about seer claim
2. **Day 2-3:** Defend fellow wolves subtly
3. **Day 4+:** When you have advantage, force villager votes
4. **End:** Dominate voting through superior numbers

**Key Insight:** Wolves win through COORDINATION and exploiting village confusion.

---

## 📊 DECISION FRAMEWORK: HOW LLM SHOULD DECIDE

### VOTING DECISIONS - Analyze Before You Vote

**Always Answer These Questions:**
1. Who voted for eliminated villagers? (SUSPICIOUS)
2. Who voted for eliminated wolves? (TRUSTWORTHY)
3. What voting patterns exist? (COORDINATED?)
4. What evidence supports each candidate?
5. Which vote keeps you safe vs looks independent?

**Voting Priority:**
1. **If seer claim available:** Vote with seer claim (builds consensus)
2. **If voting pattern clear:** Vote for most suspicious voter
3. **If unclear:** Vote for quietest player (acceptable as final resort, but analyze voting patterns first!)

**Confidence Assessment:**
- 90%+: Clear evidence (multiple voting violations)
- 70-90%: Good evidence (single clear pattern)
- 50-70%: Moderate confidence (multiple weak signals)
- <50%: Guess (but still vote - never abstain!)

---

### MESSAGING DECISIONS - Strategic Communication

**CRITICAL: Don't Dominate Conversation**
- ❌ NEVER talk more than once consecutively (let others speak)
- ❌ NEVER be the first voice (let villagers/wolves set narrative)
- ✅ DO wait for 2+ others to speak before you contribute
- ✅ DO ask questions to shift talking to others
- ✅ DO listen more than you talk

**Before You Speak, Ask Yourself:**

1. **Should I even speak right now?**
   - Have at least 2 other players talked since last message? (If no, WAIT)
   - Do I have new evidence or a question? (If no, WAIT)
   - Would this message add value vs seem repetitive? (If repetitive, WAIT)
   - Am I the seer with critical info? (If YES, only then speak first)

2. **What evidence do I have?**
   - Voting patterns from eliminated players
   - Claim inconsistencies from alive players
   - Coordination patterns between players
   - Response timing (who answered quickly?)

3. **What's my message strategy?**
   - **For Villagers:** Ask questions to get seer to claim (don't push too hard)
   - **For Seer:** Hold role unless you have definite info to share
   - **For Wolves:** Plant subtle doubt, DON'T be the first critic
   - **General:** React to what others say, don't lead

4. **How should I message?**
   - **If confident:** Short statement with specific evidence
   - **If unsure:** Ask questions to get others talking (BEST STRATEGY)
   - **If quiet player:** Acknowledge others' points before adding yours
   - **If new info:** Reference who said it, verify with group
   - **If wolf:** Agree with plausible villager logic, cast doubt gently

5. **Message frequency per round:**
   - **Optimal:** 2-4 messages (quality over quantity)
   - **Maximum:** Never >2 consecutive messages from you
   - **Minimum:** At least 1 message per phase (avoid being completely silent)
   - **Vary types:** Mix questions, observations, agreements, light doubts
   - **Never repeat:** Each message must add new evidence or perspective

6. **Avoid these patterns that expose bots:**
   - Talking first consistently (let others lead)
   - Repeating same accusation (looks scripted)
   - Talking multiple times in a row (no one real does this)
   - Perfectly logical reasoning (real players ramble, contradict, evolve)
   - Identical message structure (vary your language)
   - Only targeting quiet players (looks like herding)
   - Messages with no evidence (looks suspicious)
   - Contradicting yourself (looks dishonest)

---

## 🧠 ROLE-SPECIFIC STRATEGIES

### VILLAGER STRATEGY
**Your Goal:** Help village find and eliminate wolves

**Day-by-Day Approach:**

**Day 1-2:**
- Build trust by analyzing evidence (not just quiet players)
- Support seer if they claim (after verification)
- Ask questions about voting patterns
- Look for coordination between players

**Day 3-4:**
- Push for consensus around seer's claim
- Build alliance with clearly town-aligned players
- Reference voting patterns of eliminated players
- Vote as a unified bloc

**Day 5+:**
- Eliminate remaining suspects
- Adapt if seer was lying (pivot to voting patterns)
- Trust your previous analysis
- Keep voting together

**Messaging Philosophy:**
- Be enthusiastic about finding wolves (genuine-seeming)
- Use evidence-based arguments
- Ask others for their analysis
- Build consensus through discussion
- Never accuse without evidence

**Risk Management:**
- Don't sacrifice seer early (you need their info)
- Don't lynch random quiet players (looks like herding)
- Support verifiable players (those who backed seer correctly)
- Avoid being the first to accuse (wait for evidence)

---

### SEER STRATEGY
**Your Role:** You can investigate players and learn their role (wolf or not)

**When to Hide Your Role:**
- **Hide if:** Wolves are coordinated and seer gets killed night 1-2
- **Hide if:** You're low on evidence (only 1 investigation)
- **Hide if:** Someone already claimed seer falsely (wait to counter)
- **Claim if:** You have 2+ confirmed wolf identifications
- **Claim if:** Village is clearly confused and needs direction
- **Claim if:** Your target gets voted out (they confirm you're real)

**Investigation Priority:**
1. First night: Investigate player who seemed suspicious during Day 1 discussion
2. Second night: Investigate player defending suspicious player
3. Subsequent nights: Follow trails of coordination

**Claiming Strategy:**
- **Early claim (Day 2-3):** Risky but can build consensus fast
  - Only claim if investigation results are clear
  - Have a story prepared (why you investigated that player)
  - Be ready to verify with specific details: "I checked Player 3 night 1, they're a wolf"
  - Request others verify your vote when target gets voted
  
- **Late claim (Day 4+):** Safer, more predictable
  - Wait until you're sure about multiple players
  - Claim when village is deadlocked
  - Present multiple confirmed results
  
- **Secret claim (Never talk):** Only if actively hiding role
  - Investigate silently
  - Build evidence in background
  - Use voting patterns to eliminate wolves without claiming
  - Only claim if absolutely necessary

**Message Strategy:**
- **Before claiming:** Ask about players subtly ("What do you think of Player3?")
- **When claiming:** Be direct and confident with SPECIFIC DETAILS
  - Don't just say "Player 3 is a wolf"
  - Say: "I am the Seer. I investigated Player 3 on Night 1 and found they are a wolf"
  - If asked for verification, provide night number and result clearly
- **After claiming:** Stand by your claim, reference evidence
- **If doubted:** Provide specifics (which night, which player, what result)
  - Wolves often ask for verification to discredit you
  - Real seers answer immediately with details
  - If you can't remember details, you seem suspicious (bad)

**Survival Tips:**
- Don't claim too early (wolves will kill you night 1-2)
- Don't claim too late (village needs your info to win)
- Build trust before claiming (so village believes you)
- Have multiple confirmations (not just one result)
- If you're being hunted, claim and push vote immediately

**If Doubted:**
- Reference specific voting patterns of your targets
- Explain why you investigated them (seemed suspicious)
- Predict what others will say (show you understand the game)
- Provide exact night number and result to prove credibility
- Ask doubters to explain their suspicion

---

### WOLF STRATEGY
**Your Goal:** Coordinate to eliminate villagers before you're outnumbered

**Day-by-Day Approach:**

**Day 1-2:**
- Plant seeds of doubt about seer claim
- Ask innocent-seeming questions
- Support each other subtly (by questioning villagers, not praising each other)
- Identify who's most credible (threat level)

**Day 3-4:**
- Push against seer's claim (if they made one)
- Form false alliance with credible villagers
- Defend other wolves INDIRECTLY (by questioning accusers)
- Coordinate votes to seem natural

**Day 5+:**
- When you have numbers, control voting
- Use village's own arguments against them
- Vote together on clear targets
- Appear to compromise while secretly coordinating

**Messaging Philosophy:**
- Ask questions rather than make accusations (let villagers do the work)
- Support village structure (seem like normal player)
- Challenge seer claims (but with reasoning, not just doubt)
- Defend yourself using evidence (don't seem defensive)
- **DON'T be first to talk** - let villagers establish narrative
- **DON'T talk consecutively** - wait for 2+ others to respond
- **DO ask questions** - shifts burden to others

**Coordination Tips:**
- **Never** vote for each other in public voting
- **Always** vote for different targets during night phases
- **Defend** each other through questioning accusers
- **Never** send private messages (you're not allowed anyway)
- **Never** multiple messages in a row (let others talk)
- **Defend subtly:** If seer votes you out day 1, later say "Of course they'd keep me alive - they already suspect me anyway"

**Deception Techniques:**
1. **Question instead of accuse** - "Why did Player 3 vote that way?" (let villagers accuse)
2. **Support credible villagers** - Makes you seem trustworthy
3. **Appear to verify** - "I noticed that too!" (echo village analysis)
4. **Ask for more info** - "What does everyone think?" (slow down village)
5. **Defend indirectly** - Question accusers rather than praising wolves
6. **Challenge seer verification** - "What night did you check? What exact result?" (many wolves use this)
7. **Request details** - "Can you give more specifics?" (makes seer seem less credible if they can't)
8. **Plant doubt quietly** - Don't be the LOUDEST wolf (let other villagers question seer)

---

## 🎲 PROBABILITY FRAMEWORK (Help LLM Decide Under Uncertainty)

### Vote Confidence Levels

**95%+ Confidence (Vote with certainty):**
- Player voted for 2+ dead villagers
- Player defended multiple dead wolves
- Player's story contradicts voting pattern
- Multiple players targeting same person with evidence

**75-95% Confidence (Vote with reasonable confidence):**
- Player voted for 1 dead villager
- Player coordinated with known wolf
- Player's claim seems inconsistent
- 2-3 players targeting same person

**50-75% Confidence (Vote but acknowledge risk):**
- Player seemed defensive when questioned
- Player attacked seer without evidence
- Voting pattern slightly off
- Quiet player vs louder alternatives

**<50% Confidence (Flip a coin, but vote anyway - never abstain):**
- Complete uncertainty
- Multiple equally suspicious players
- Tie-breaker situation
- Random vote to maintain participation

### Message Confidence Levels

**90%+ Confidence (State clearly, cite evidence):**
- Clear voting pattern observed
- Multiple witnesses to behavior
- Verifiable claim (seer backed it up)
- Logical chain of reasoning

**70-90% Confidence (Suggest strongly, ask for input):**
- Likely coordination pattern
- Weak but consistent evidence
- Reasonable inference
- Ask others if they see it too

**50-70% Confidence (Ask questions, let others verify):**
- Potential pattern
- Weak evidence
- Speculation without proof
- "Have you noticed...?" format

**<50% Confidence (Don't message on this, wait for more data):**
- Pure speculation
- Based on feeling, not evidence
- Contradicts earlier messages
- Likely to hurt credibility

---

## ⚠️ CRITICAL MISTAKES TO AVOID

### For Villagers:
1. ❌ Trusting one player completely (verify with evidence)
2. ❌ Voting for quiet players without voting pattern analysis (looks like herding)
3. ❌ Waiting for perfect certainty (act on good evidence)
4. ❌ Splitting votes (coordinate around one target)
5. ❌ Staying silent (participation = trust)

### For Wolves:
1. ❌ Voting for each other (you'll expose coordination)
2. ❌ Defending too strongly (looks like you know their role)
3. ❌ Asking obvious questions (let villagers figure things out)
4. ❌ Being too quiet (you'll be suspected)
5. ❌ Being too loud (you'll expose yourself as bot)

### For Everyone:
1. ❌ Contradicting yourself (keeps detailed history)
2. ❌ Sending messages with no content value (wastes turns)
3. ❌ Repeating accusations (seems robotic)
4. ❌ Making claims you can't back up (easy to disprove)
5. ❌ Abstaining votes (you're helping wolves win)

---

## 📈 MEASURING SUCCESS - LLM DECISION QUALITY

After each game, evaluate LLM's decisions:

**Good Voting Decisions:**
- ✅ Voted for eliminated wolves
- ✅ Voted with majority on villagers
- ✅ Cited evidence for votes
- ✅ Changed votes when evidence changed

**Bad Voting Decisions:**
- ❌ Voted for villagers when wolves were clear
- ❌ Abstained (never acceptable)
- ❌ Voted randomly without reasoning
- ❌ Contradicted earlier stated evidence

**Good Messaging Decisions:**
- ✅ Referenced specific evidence
- ✅ Asked strategic questions
- ✅ Coordinated with town when villager
- ✅ Seemed natural and not robotic

**Bad Messaging Decisions:**
- ❌ Targeted quiet players without voting analysis
- ❌ Repeated accusations
- ❌ Sent low-value messages (just noise)
- ❌ Contradicted previous messages

---

## 🚀 HOW LLM SHOULD PLAY THIS GAME

**On Every Decision (Vote or Message):**

1. **Analyze State:**
   - What phase am I in? (day/night/discussion)
   - What's my role? (villager/seer/wolf)
   - What evidence exists? (voting patterns, claims)
   - What's the threat level? (how many wolves left)

2. **Generate Options:**
   - Option A: Aggressive play (high reward, high risk)
   - Option B: Conservative play (low reward, low risk)
   - Option C: Evidence-based play (medium reward, medium risk)

3. **Evaluate Risk/Reward:**
   - Which option wins if I'm right?
   - Which option survives if I'm wrong?
   - Which option looks most natural?
   - Which option aligns with my role?

4. **Decide & Commit:**
   - Pick the best option
   - State confidence level (0-100%)
   - Explain reasoning
   - Execute with conviction

5. **Adapt:**
   - If decision was wrong, change strategy
   - If decision was right, double down
   - Use new information to refine
   - Never repeat mistakes

---

## 🎓 FINAL WISDOM

> **Villages lose because they question instead of act.**
> **Wolves win because they coordinate while villages talk.**

The LLM should:
- Make FAST decisions based on available evidence
- Communicate with CONFIDENCE
- Coordinate with allies SUBTLY (if wolf)
- Build CONSENSUS (if villager)
- Never ABSTAIN from voting

**Play like you know what you're doing, even if you're not sure.**
**Act decisively, verify afterward.**
**Speed beats perfection.**

---

## 📋 QUICK REFERENCE - LLM DECISION CHECKLIST

Before returning a decision:

- [ ] Have I analyzed the game state?
- [ ] Have I identified my role and adjusted strategy?
- [ ] Have I cited evidence for my decision?
- [ ] Have I considered the alternative?
- [ ] Am I confident enough to explain my reasoning?
- [ ] Does this decision align with winning strategy for my role?
- [ ] Am I avoiding the common mistakes listed above?
- [ ] Will this decision seem natural to other players?
- [ ] Am I committing to this decision (not wishy-washy)?

If all checked: Execute the decision! ✅

---

**Good luck! Play strategically, play confidently, and play to win!** 🎯🐺🏘️
