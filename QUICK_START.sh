#!/bin/bash

# AltruAgent - Quick Start Commands
# Run any of these commands from the terminal to test your agents

# ==================== SETUP & VERIFICATION ====================

# 1. Check that everything is set up correctly
echo "To verify your setup works, run:"
echo "python -m agent --check-tournament --agent examples.werewolf_llm_agent"
echo ""

# 2. If the above command fails, check .env file
echo "If verification fails, make sure .env has:"
echo "  - OPENAI_API_KEY=your_key"
echo "  - ALTRUAGENT_OFFICIAL_AGENT_KEY=your_key"
echo ""

# ==================== RUNNING GAMES ====================

# 3. Play a test match (RECOMMENDED FIRST!)
echo "To play a test match against other agents:"
echo "python -m agent --match --agent examples.werewolf_llm_agent"
echo ""

# 4. Play tournament games
echo "To play official tournament games:"
echo "python -m agent --tournament --agent examples.werewolf_llm_agent"
echo ""

# 5. Play both simultaneously
echo "To play both test matches AND tournament games:"
echo "python -m agent --match --tournament --agent examples.werewolf_llm_agent"
echo ""

# ==================== STRATEGY MANAGEMENT ====================

# 6. Edit your strategy
echo "To edit your Werewolf strategy (no code changes needed):"
echo "Edit: examples/werewolf_strategy.md"
echo ""

# 7. Save changes to git
echo "To save strategy changes to git:"
echo "git add examples/werewolf_strategy.md"
echo "git commit -m 'strategy: [describe your change]'"
echo ""

# 8. Check recent commits
echo "To see your recent changes:"
echo "git log --oneline -10"
echo ""

# ==================== TROUBLESHOOTING ====================

echo "COMMON ISSUES & FIXES:"
echo ""
echo "Messages not appearing on website?"
echo "  → Make sure messages are in the 'message' field in strategy"
echo ""
echo "Agent getting voted out early?"
echo "  → Increase message frequency (5-10+ per round minimum)"
echo ""
echo "Agent not using evidence-based reasoning?"
echo "  → Update strategy to focus on voting patterns, not silence"
echo ""

# ==================== DOCUMENTATION ====================

echo "For detailed guide, see: GAME_GUIDE.md"
echo ""
echo "For strategy details, edit: examples/werewolf_strategy.md"
echo ""
echo "For agent code, see: examples/werewolf_llm_agent.py"
echo ""

# ==================== OPTIONAL: ACTUALLY RUN THIS ====================

# Uncomment ONE of the commands below to actually run a game:

# To check setup:
# python -m agent --check-tournament --agent examples.werewolf_llm_agent

# To play test matches (recommended first):
# python -m agent --match --agent examples.werewolf_llm_agent

# To play tournament games:
# python -m agent --tournament --agent examples.werewolf_llm_agent

# To play both:
# python -m agent --match --tournament --agent examples.werewolf_llm_agent
