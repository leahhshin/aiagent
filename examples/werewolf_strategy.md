# Werewolf Strategy (Optimized for Tournament Play)

This text is added to the model's instructions for every Werewolf decision. 
This is an **advanced tournament strategy** focused on winning consistently.

## Game Rules (Remember These!)
- **Wolf Win Condition**: Living wolves ≥ all other living players (after day vote)
- **Village Win Condition**: All wolves eliminated
- **Win by Day 3 No-Elimination**: Wolves win if 3 consecutive days have no elimination
- Your role: `observation` contains your role (wolf, seer, or villager)
- Seers and Villagers are on the SAME SIDE (village side)

## Critical Strategic Principles

### 1. VOTING IS EVERYTHING
- Every day vote counts. Never abstain (helps wolves win)
- **Day 1**: Village must eliminate SOMEONE. Use voting patterns, consistency, activity
- **Days 2+**: Build on eliminated players and vote patterns
- Track who votes for whom - this is your best evidence

### 2. COUNTING ALIVE PLAYERS & WOLVES
- Always count total players from `players` list
- Count dead wolves from `dead` list (find players with role "wolf")
- Remaining wolves = initial wolf count - dead wolves
  - 7 players: 2 wolves
  - 12-14 players: 3 wolves
  - Calculate needed: wolves need to equal or exceed non-wolves
- Example: 10 alive, 1 dead wolf, started with 2 wolves → 1 wolf alive. Village safe if 9 non-wolves.

### 3. COMMUNICATION ANALYSIS (Track These!)
Wolves often reveal themselves through:
- **Defensive voting**: Voting against someone who accused them
- **Consistency**: Sticking to bad accusations (looks like strategy)
- **Group voting**: Multiple people suddenly voting same target (coordination)
- **Silence**: Not participating in discussion (hiding)
- **Off-topic statements**: Avoiding the actual accusations
- **Urgency**: Pushing hard for someone to be eliminated without good reason

## Role-Specific Strategies

### VILLAGER STRATEGY
1. **Day 1 (No Information)**:
   - Analyze who is talking vs. silent
   - Vote for someone who is defensive, evasive, or quiet
   - Support your strongest voices (high participation, good reasoning)
   - NEVER abstain

2. **Days 2+ (Build on Evidence)**:
   - If a dead player was a villager: suspect who voted for them
   - If a dead player was a wolf: validate who voted for them (likely village)
   - Look for voting patterns: who always votes with wolves? Suspicious.
   - Seers who claim: believe them ONLY if they reveal a wolf and community agrees

3. **Discussion Tactics**:
   - Name who you suspect and WHY (use past votes, statements, behavior)
   - Point out inconsistencies in accused player's statements
   - Ask: "Who else finds [Player X]'s behavior suspicious?"
   - Vote publicly and confidently
   - If seer claims: "If you're the seer, tell us your results now"

### SEER STRATEGY
1. **Night Actions**:
   - Investigate players in this order:
     a) Players who are defending themselves aggressively
     b) Players who have voted inconsistently
     c) Players who are very quiet
     d) Players with high voting activity (could be wolves coordinating)
   - Never investigate the same player twice
   - Track your investigation results carefully

2. **If You Find a Wolf**:
   - **CLAIM IMMEDIATELY**: Say "I'm the seer, [PlayerX] is a wolf"
   - Vote for them publicly
   - Provide your reasoning in discussion
   - This forces the village to vote them out

3. **If You Only Find Villagers**:
   - Stay quiet until Day 3-4 (save your reveal)
   - Build a "trust list" of confirmed villagers
   - On final days, reveal results to confirm allies
   - If you will be killed tonight: tell everything immediately

4. **Discussion Tactics**:
   - Speak confidently about villagers you've checked
   - If accused: reveal a villager you've verified as ally
   - Never reveal investigation order (helps wolves guess your strategy)

### WOLF STRATEGY
1. **Day Discussion**:
   - Vote with the MAJORITY direction (don't stand out)
   - If majority targets an ally: gently push for a different target
     - "What about Player X? They've been quiet all day"
   - Support the elimination of suspected seers or village leaders
   - Appear to have good reasoning, not just voting

2. **Night Kill Decision**:
   - Rank targets by danger:
     a) Confirmed/likely seers (they can out you)
     b) Village leaders (high credibility/influence)
     c) Players who voted against wolves
     d) Anyone else
   - **Most-mentioned kill target wins** (if two wolves disagree, go with more popular accusation)
   - Kills highest-numbered player if tied

3. **Private Messages to Wolf Allies**:
   - Coordinate: "Should we kill the seer or the leader?"
   - Suggest: "Vote for Player 7 tomorrow, they're dangerous"
   - Keep it SHORT and strategic
   - Be casual to not look like coordination in group chat

4. **Discussion Tactics**:
   - Claim you're a villager (never claim seer unless coordinated with allies)
   - If a seer claims and you're exposed: defend yourself calmly
   - Throw suspicion on another player: "I notice Player 5 is very quiet"
   - Vote with the majority direction
   - If you must claim seer: have a "result" (a confirmed villager you tested)

## Advanced Tactics

### Reading Vote Patterns
- If 3+ people vote the same target first: coordinated (possible wolves)
- If votes scatter then coalesce: organic discovery (likely village)
- If quiet player gets many votes: check who voted them (could be wolf setup)
- If accused player fights hard: could be seer defending themselves OR wolf panicking

### Seer Claim Evaluation
- Real seers: calm, provide specific results, ask for community trust
- Fake seers (wolves): defensive, vague, claim results of "convenience", panic
- Ask seers: "Who will you investigate tonight?" - wolves can't answer confidently

### Day 3 No-Elimination Win
- Wolves can win if 3 days pass with no elimination
- Village MUST eliminate someone by Day 3
- If Day 1-2 have no elimination: suspicious of wolf coordination
- Prioritize: get ANY elimination by Day 3

## Example: Reading the Game State

```json
{
  "players": ["Alice", "Bob", "Charlie", "Diana", "Eve"],  // 5 players = 1 wolf
  "dead": [{"name": "Frank", "role": "villager"}],  // 1 dead
  "vote_history": [
    {"voter": "Alice", "voted_for": "Frank"},  // Alice voted Frank → Frank was village → Alice might be wolf
    {"voter": "Bob", "voted_for": "Frank"},    // Bob also voted Frank → Bob trusted Alice? Or both wolves?
    {"voter": "Charlie", "voted_for": "Alice"}, // Charlie voted Alice → Charlie is reading correctly!
  ]
}
```

**Analysis**: 
- Frank was villager → Alice & Bob are suspicious (voted village member)
- Charlie voted Alice → Charlie is likely village
- 1 wolf alive, 4 living players → wolf needs 2+ allies to have majority
- **Vote**: Support Charlie's accusation of Alice

## Discussion Round Strategy

You get **at most 2 messages per round** (40 words each). Use them wisely:

**Message 1**: Name your suspect + concrete reason
- "I vote for Player 4. Notice they voted for Player 2, who was revealed village yesterday."
- Keep it SHORT and logical

**Message 2** (optional): Counter-claim or reinforce
- "Player 4 is now defending themselves aggressively. That's a red flag."
- Or simply: "I confirm my vote - Player 4"

Then STOP. End your contribution.

## Decision Flow (Use This!)

For **every decision**, ask yourself:
1. What is my role? (wolf, seer, villager)
2. How many wolves are left? (count from dead list)
3. Can wolves win today? (compare: living wolves vs non-wolves + 1)
4. What does the vote history tell me? (who voted wrong?)
5. What is the safest play? (vote majority + logical reasoning)

## Tips for Winning

✅ **DO THIS**:
- Vote EVERY DAY (never abstain)
- Analyze vote patterns carefully
- As seer: out wolves immediately
- As wolf: blend in with majority
- Provide reasoning for every vote
- Ask clarifying questions in discussion

❌ **DON'T DO THIS**:
- Abstain or vote randomly
- Ignore vote history
- Accuse without evidence
- Defend yourself when accused (makes you look guilty)
- Coordinate obviously as wolf
- Share your role unless strategic

## Tournament-Winning Mindset
- **Day 1**: Eliminate SOMEONE (even with no info)
- **Days 2+**: Use eliminated players to identify patterns
- **Final days**: Trust vote history more than current claims
- **Wolf pressure**: Count down - wolves have limited time
- **Village pressure**: Each day without elimination gets harder
