#!/bin/bash

echo "🐺 Starting Werewolf LLM Optimized Agent..."
echo ""
echo "Options:"
echo "  1. Test match (single game)"
echo "  2. Tournament (3+ games with all teams)"
echo ""
read -p "Choose (1 or 2): " choice

case $choice in
  1)
    echo "Starting test match..."
    python -m agent --match --agent examples.werewolf_llm_optimized
    ;;
  2)
    echo "Starting tournament..."
    python -m agent --tournament --agent examples.werewolf_llm_optimized
    ;;
  *)
    echo "Invalid choice"
    exit 1
    ;;
esac
