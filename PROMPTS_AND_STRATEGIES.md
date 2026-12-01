# Agent Development: Prompts & Strategies

This document contains the LLM prompts and strategies used in the Pokemon and Werewolf agents, which can be refined further to improve tournament performance.

## Pokemon Agent Prompts

### Draft Phase Prompt

**System Message:**
> You are a Pokémon VGC expert playing a draft game. Make strategic picks based on team composition and metagame knowledge.

**Decision Context:**
- Current picks by both players
- Available cards to choose from
- Team synergy requirements (Item Clause: 6 different items)
- Opponent's draft strategy

**Strategy Considerations:**
1. **Type Coverage**: Ensure team has good coverage of common types
2. **Speed Tiers**: Mix of fast and slower Pokemon for doubles synergy
3. **Roles**:
   - Sweepers (high attack, good speed)
   - Defensive walls (high defense/special defense)
   - Setup users (screens, tailwind, trick room)
4. **Synergies**:
   - Weather teams (rain, sun, hail, sandstorm)
   - Trick Room teams
   - Screens teams
   - Terrain teams

**Example Prompt Enhancement:**
```json
{
  "my_picks": ["Kyogre", "Salamence"],
  "opponent_picks": ["Incineroar", "Landorus-Therian"],
  "available_cards": ["Venusaur", "Gastrodon", "Thundurus", ...],
  "analysis_requested": "What Pokemon completes my rain team and covers Incineroar's weaknesses?",
  "constraints": ["Must have different item than Kyogre", "Synergizes with Kyogre's rain"]
}
```

### Team Preview Prompt

**Strategy:**
- Select 4 of 6 Pokemon
- Choose 2 as leads based on:
  - Opponent's visible team composition
  - Matchup favorability
  - Setup potential
  - Speed advantage

**Example Enhancement:**
```json
{
  "my_roster": {"Kyogre": {...}, "Salamence": {...}, ...},
  "opponent_roster": {"Incineroar": {...}, "Landorus": {...}, ...},
  "decision": "Choose 4 Pokemon that have best matchups and 2 optimal leads",
  "considerations": [
    "Avoid opposing sun-based teams with rain setup",
    "Lead with speed advantage if possible",
    "Preserve defensive pivots in reserves"
  ]
}
```

### Battle Phase Prompt

**Strategy:**
- Maximize damage to opponent's active Pokemon
- Predict opponent's switches
- Manage resources (switch count, HP)
- Activate weather/terrain if beneficial

**Move Selection Logic:**
1. **Attacking**: Prioritize super-effective moves
2. **Switching**: Switch if outmatched or to set up
3. **Setting up**: Use screens, weather, terrain if beneficial
4. **Stalling**: Switch defensively if needed

---

## Werewolf Agent Prompts & Strategies

### Villager Strategy

**Core Objectives:**
1. Find the Werewolves
2. Collaborate with other Villagers
3. Eliminate all wolves before majority is reached

**Analysis Framework:**
- **Claim Analysis**: Did players' claims match revealed information?
- **Voting Patterns**: Who votes similarly? Do votes contradict claims?
- **Discussion Activity**: Who asks questions vs. makes claims?
- **Confidence**: How certain are they in their claims?

**Example Voting Prompt:**
```json
{
  "my_role": "villager",
  "phase": "voting",
  "players": [
    {"position": 0, "status": "alive", "revealed_role": null},
    {"position": 1, "status": "eliminated", "revealed_role": "villager"},
    {"position": 2, "status": "alive", "revealed_role": null}
  ],
  "discussion_summary": "Player0 claimed to be Seer but couldn't verify Player1. Player2 vouched for Player0.",
  "analysis": "Who is most likely wolf? Who contradicts evidence?",
  "reasoning_needed": "Confidence score for each suspect"
}
```

**Message Strategy:**
- Ask clarifying questions
- Share observations and logic
- Build coalition with trusted players
- Express doubts about suspicious players

**Example Message Prompt:**
```json
{
  "action": "send",
  "message_goal": "Get Player3 to explain their voting pattern and eliminate suspicion",
  "word_limit": 40,
  "example": "Player3, you voted for Player1 yesterday but Player1 was verified villager. Why?"
}
```

### Seer Strategy

**Core Objectives:**
1. Use checks to identify wolves
2. Guide villagers without revealing self early
3. Survive to endgame to secure victory

**Information Management:**
- Determine when to reveal identity
- Use checks strategically (check high-suspicion targets)
- Coordinate with Village subtly
- Protect identity when possible

**Example Check Strategy:**
```json
{
  "my_role": "seer",
  "checked_so_far": [
    {"player": 0, "revealed_as": "villager"},
    {"player": 2, "revealed_as": "werewolf"}
  ],
  "living_players": [1, 3, 4],
  "who_to_check_next": "Who is most likely wolf among living players?"
}
```

**Messaging Strategy:**
- Subtle hints about checks without revealing
- Build trust with identified villagers
- Redirect suspicion away from verified villagers
- Never reveal yourself unless necessary

### Werewolf Strategy

**Core Objectives:**
1. Survive to majority
2. Identify and eliminate Seer and Villagers
3. Coordinate with other wolves without detection

**Concealment Tactics:**
- Create false claims with supporting narrative
- Vote strategically to avoid suspicion
- Support other wolves' narratives
- Create confusion about voting patterns

**Example Wolf Voting Prompt:**
```json
{
  "my_role": "werewolf",
  "ally_wolves": [3, 5],
  "phase": "voting",
  "goal": "Eliminate a villager without revealing ourselves",
  "constraints": [
    "Don't vote obviously together",
    "Create plausible alternative narrative",
    "Make it seem like village action"
  ],
  "analysis": "Which villager is safest to eliminate?"
}
```

**Team Communication (Private):**
- Wolves discuss targets in night phase
- Coordinate voting without being obvious
- Decide who plants false claims
- Plan long-term strategy

**Message Strategy:**
- Create false claims to explain voting
- Ask questions that make you seem like villager
- Defend fellow wolves indirectly
- Redirect suspicion toward other targets

---

## LLM Configuration for Best Results

### Recommended Settings

```python
# Provider configuration
OPENAI_MODEL = "gpt-4o-mini"  # Faster, good reasoning
TEMPERATURE = 0.7             # Balanced strategic thinking
TOP_P = 0.9                   # Good diversity
MAX_TOKENS = 500              # Sufficient for game decisions

# Advanced settings
TIMEOUT_SECONDS = 20          # Time limit per decision
RETRY_ON_INVALID = True       # Retry with error feedback
```

### Prompt Optimization Tips

1. **Be Specific**: Include exact game state, not general concepts
2. **Show Examples**: Demonstrate desired reasoning in system message
3. **Use Constraints**: List explicit requirements for the decision
4. **Provide Context**: Game history, previous decisions, patterns
5. **Request Reasoning**: Ask model to explain its decision

### Common Mistakes to Avoid

❌ **Too Vague**: "Make a good draft pick"
✅ **Better**: "Draft a Pokemon that completes a rain-based weather team, considering opponent has Incineroar which dislikes water"

❌ **Too Complex**: Dump entire game state
✅ **Better**: Provide summary of key recent events

❌ **Unclear Constraints**: "Vote for someone suspicious"
✅ **Better**: "Vote for the player who most contradicts the Seer's revealed information"

---

## Performance Tuning

### For Better Pokemon Decisions

**Increase prompt detail:**
- Include current weather/terrain
- List active abilities of opponent Pokemon
- Provide speed tiers of active Pokemon
- Note remaining switches each player has

**Add strategic context:**
- Expected metagame threats
- Team archetypes in common play
- Known synergies to avoid
- Counter-play opportunities

### For Better Werewolf Decisions

**Enhance analysis:**
- Quote exact previous statements from each player
- Track vote consistency across rounds
- Identify common voting patterns
- Note who vouches for whom

**Improve messaging:**
- Request player names, not just numbers
- Provide recent message excerpts
- Ask for specific rhetorical strategy
- Request tone matching village expectations

---

## Example Conversation with LLM

### Pokemon Draft Example

**User**: "I'm in draft phase of VGC doubles. I've picked Kyogre and Salamence. Opponent picked Incineroar and Landorus-Therian. These cards are available: Venusaur, Gastrodon, Thundurus, Crobat, Ferrothorn, Urshifu, Calyrex-Shadow. What should I pick?"

**Analysis the Model Might Provide**:
1. Kyogre + Salamence is a rain team foundation
2. Incineroar is weak to water/ground
3. Thundurus could provide speed/special attack boost
4. Gastrodon provides ground immunity and completes water synergy
5. Ferrothorn could provide defensive cover

**Recommended Pick**: Gastrodon (completes rain team synergy, covers Incineroar weakness)

### Werewolf Discussion Example

**User**: "I'm a villager. Player0 claimed to check Player2 and found them villager. Player1 voted for Player2 anyway. Player3 stayed quiet. What should I say?"

**Analysis the Model Might Provide**:
1. Player1's vote contradicts Player0's check
2. Either Player1 is wolf/confused, or Player0 is lying
3. Player3's silence is suspicious
4. Need to create coalition with verified players

**Recommended Message**: "I believe Player0 is trustworthy based on their logic. Player1, can you explain why you voted for someone Player0 verified?"

---

## Resources for Improvement

### Study Materials
- Pokémon VGC metagame articles
- Common team archetypes
- Type effectiveness charts
- Competitive Werewolf strategies

### Analysis Tools
- Logging agent decisions
- Tracking decision accuracy
- Analyzing opponent strategies
- Recording conversation patterns

### Community Resources
- VGC tournament coverage
- Werewolf strategy discussions
- LLM prompt engineering guides
- Game theory papers on social deduction

---

## Conclusion

The agents use LLM-based decision-making guided by structured prompts. Performance can be improved by:

1. **Refining prompts** with more specific instructions
2. **Adding context** about game state and history
3. **Requesting reasoning** to improve decision quality
4. **Tracking patterns** in opponent behavior
5. **Tuning model parameters** for game-specific needs

The foundation is solid and ready for tournament—now it's about continuous improvement through experimentation and analysis! 🎮
