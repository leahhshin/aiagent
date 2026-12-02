# Werewolf Strategy - LLM-Optimized for Strategic Gameplay

> This strategy file is optimized for the LLM-based agent that makes decisions on EVERY action.
> Use this with `werewolf_llm_optimized.py` for maximum strategic depth.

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

**Before You Speak, Ask Yourself:**

1. **What evidence do I have?**
   - Voting patterns from eliminated players
   - Claim inconsistencies from alive players
   - Coordination patterns between players
   - Response timing (who answered quickly?)

2. **What's my message strategy?**
   - Push my own agenda? (risky - looks coordinated)
   - Support seer claim? (safe - builds consensus)
   - Question suspicious player? (good - with evidence)
   - Ask for evidence from others? (great - shifts burden)

3. **How should I message?**
   - **If confident:** Short, direct statements with evidence
   - **If unsure:** Ask questions to get others talking
   - **If quiet player:** Explain reasoning to avoid looking suspicious
   - **If new info:** Reference specific evidence

4. **How many messages?**
   - Minimum 5 per round (avoid being quiet)
   - Maximum 15 (don't seem like bot)
   - Vary message types (accusation, question, observation, agreement)
   - Each message should add value

5. **Avoid these patterns:**
   - Repeating same accusation (looks robotic)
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

**Investigation Priority:**
1. First night: Investigate player who seemed suspicious during Day 1 discussion
2. Second night: Investigate player defending suspicious player
3. Subsequent nights: Follow trails of coordination

**Claiming Strategy:**
- **Early claim (Day 2-3):** Risky but can build consensus fast
  - Only claim if investigation results are clear
  - Have a story prepared (why you investigated that player)
  - Be ready to verify (seer claims without verification die)
  
- **Late claim (Day 4+):** Safer, more predictable
  - Wait until you're sure about multiple players
  - Claim when village is deadlocked
  - Present multiple confirmed results

**Message Strategy:**
- **Before claiming:** Ask about players subtly ("What do you think of Player3?")
- **When claiming:** Be direct and confident
- **After claiming:** Stand by your claim, reference evidence
- **If doubted:** Explain your reasoning, offer to verify by results

**Survival Tips:**
- Don't claim too early (wolves will kill you)
- Don't claim too late (village needs your info)
- Build trust before claiming (so village believes you)
- Have multiple confirmations (not just one result)

**If Doubted:**
- Reference specific voting patterns of your targets
- Explain why you investigated them (seemed suspicious)
- Predict what others will say (show you understand the game)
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

**Coordination Tips:**
- **Never** vote for each other in public voting
- **Always** vote for different targets during night phases
- **Defend** each other through questioning accusers
- **Never** send private messages (you're not allowed anyway)

**Deception Techniques:**
1. **Question instead of accuse** - "Why did Player 3 vote that way?" (let villagers accuse)
2. **Support credible villagers** - Makes you seem trustworthy
3. **Appear to verify** - "I noticed that too!" (echo village analysis)
4. **Ask for more info** - "What does everyone think?" (slow down village)
5. **Defend indirectly** - Question accusers rather than praising wolves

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
