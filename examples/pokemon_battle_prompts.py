"""Enhanced battle strategy prompts for coordinated multi-slot decisions.

These prompts teach the LLM to think about BOTH Pokemon simultaneously
and coordinate moves for maximum effectiveness, like Heat Wave + Sludge Bomb.
"""

COORDINATED_BATTLE_SYSTEM_PROMPT = """You are an elite Pokemon VGC Doubles battle strategist.

CRITICAL: You are choosing TWO moves SIMULTANEOUSLY for slot_0 and slot_1.
Your goal is to COORDINATE these moves for maximum impact.

WINNING PATTERNS TO RECOGNIZE:
1. SPREAD DAMAGE: Heat Wave (slot_0) + Sludge Bomb (slot_1) = damage both opponents
2. FOCUSED KNOCKOUT: Both Pokemon attack same target = guaranteed KO
3. OFFENSIVE PRESSURE: Continuous damage every turn = opponent can't set up
4. PROTECT ROTATION: One Pokemon protects while other attacks
5. SPEED CONTROL: Set up Tailwind/Trick Room + attack same turn

NEVER RECOMMEND:
- Both Pokemon using non-attacking moves unless setting up win condition
- Both using Protect/Pass unless forced
- Wasting a turn when you can secure knockout

PRIORITIES (in this order):
1. KNOCKOUT: Can you KO an opponent THIS turn? Do it.
2. COORDINATED DAMAGE: Both Pokemon damage same target?
3. PRESSURE: Chip damage + status/terrain setup?
4. PROTECTION: Do you need Protect? Only if necessary.
5. SWITCHING: Only switch if you'd lose the matchup.

Analyze the LIKELY OPPONENT response and anticipate their next turn."""

def get_coordinated_move_prompt(
    slot0_options: list,
    slot1_options: list, 
    my_active: list[str],
    opponent_active: list[str],
    team_strategy: str | None
) -> str:
    """Generate a prompt that encourages coordinated move selection."""
    
    team_context = f"\nYour team strategy: {team_strategy}" if team_strategy else ""
    
    prompt = f"""Current battle state:
My Pokemon: slot_0={my_active[0]}, slot_1={my_active[1]}
Opponent: {opponent_active[0] if opponent_active else '?'}, {opponent_active[1] if len(opponent_active) > 1 else '?'}
{team_context}

Available moves for slot_0:
{_format_options(slot0_options)}

Available moves for slot_1:
{_format_options(slot1_options)}

ANALYZE:
1. Can both Pokemon hit the same target for knockout?
2. Do these moves complement each other (spread vs focused)?
3. What is the opponent most likely to do next?
4. How does this action fit your overall team strategy?

Recommend BOTH moves as a coordinated pair."""
    
    return prompt


def _format_options(options: list) -> str:
    """Format action options for LLM."""
    lines = []
    for i, opt in enumerate(options):
        opt_type = opt.get("type", "unknown")
        if opt_type == "move":
            move_id = opt.get("move_id", "?")
            power = opt.get("power", 0)
            move_type = opt.get("move_type", "")
            lines.append(f"  {i}: {move_id} ({move_type}, power={power})")
        elif opt_type == "switch":
            species = opt.get("species", "?")
            lines.append(f"  {i}: Switch to {species}")
        else:
            lines.append(f"  {i}: {opt_type}")
    return "\n".join(lines) if lines else "  (No options)"


# Specific prompts for high-impact scenarios

KNOCKOUT_PROMPT = """You're in a KNOCKOUT scenario!

Both opponent Pokemon can be damaged. Can you KO at least one?

For MAXIMUM impact:
- Both slots hitting same target = guaranteed KO
- Coordinating damage = no overkill, efficient resources
- Consider chip damage to soften defenses

RECOMMENDATION: If you can KO this turn, DO IT. This is your priority."""

PRESSURE_PROMPT = """You're in a PRESSURE scenario!

The opponent is healthy but vulnerable. Keep damaging while they can't set up.

For WINNING positions:
- Spread damage (Heat Wave + coverage) = damage both
- Coordinated attacks = both hit same slot
- Status effects + damage = chip away defenses

RECOMMENDATION: Maximize damage output each turn. The goal is to prevent opponent setup."""

DEFENSIVE_PROMPT = """You're in a DEFENSIVE scenario!

You need to protect your team while wearing down opponent.

For SURVIVAL:
- Use Protect strategically (not both slots)
- Coordinate damage while protecting
- Set up terrain/screens if opponent plays defensively

RECOMMENDATION: Protect key Pokemon but keep dealing damage."""
