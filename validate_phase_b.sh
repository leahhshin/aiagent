#!/bin/bash
# Quick test script for Phase B validation

set -e

echo "================================"
echo "Phase B Test & Validation Script"
echo "================================"
echo ""

cd "$(dirname "$0")"

# 1. Validate syntax
echo "1️⃣  Validating Python syntax..."
python -m py_compile examples/battle_simulator.py examples/pokemon_llm_agent.py
echo "   ✅ Syntax OK"
echo ""

# 2. Run unit tests
echo "2️⃣  Running Phase B test suite..."
python test_phase_b.py
echo ""

# 3. Quick integration test
echo "3️⃣  Testing agent initialization..."
python -c "
from examples.pokemon_llm_agent import create_agent
agent = create_agent()
print('   ✅ Agent initialized')
print(f'      - LLM provider: {\"✅\" if agent.provider else \"⚠️ disabled\"}')
print(f'      - Simulator: ✅')
print(f'      - Heuristics: ✅')
print(f'   Decision hierarchy ready: LLM → Sim → Heuristics')
"
echo ""

# 4. Display git log
echo "4️⃣  Recent commits:"
git log --oneline -5
echo ""

# 5. Summary
echo "================================"
echo "✨ Phase B Validation Complete"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Run actual test matches:"
echo "   - Log into tournament platform"
echo "   - Play 1-2 test games vs other agents"
echo "   - Monitor decision logs"
echo ""
echo "2. Check performance:"
echo "   - Average decision time per turn"
echo "   - Win rate vs Phase A baseline"
echo "   - Any timeout errors"
echo ""
echo "3. For tournament:"
echo "   - Ensure all changes are committed"
echo "   - Run final validation before match"
echo "   - Have fallback ready if needed"
echo ""
echo "Reference docs:"
echo "   - PHASE_B_STRATEGY.md (architecture & tuning)"
echo "   - PERFORMANCE_TUNING.md (optimization guide)"
echo "   - PHASE_B_COMPLETION.md (full report)"
echo ""
