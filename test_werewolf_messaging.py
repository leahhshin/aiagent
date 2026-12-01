#!/usr/bin/env python3
"""Quick test: Verify werewolf strategy emphasizes messaging."""

import os
import sys
from pathlib import Path

# Ensure we're using the local module
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv

def check_strategy_file():
    """Verify the strategy file is properly formatted."""
    
    print("\n" + "="*70)
    print("📄 CHECKING WEREWOLF STRATEGY FILE")
    print("="*70)
    
    strategy_file = Path(__file__).parent / "examples" / "werewolf_strategy.md"
    
    if not strategy_file.exists():
        print(f"❌ Strategy file not found: {strategy_file}")
        return False
    
    print(f"\n✅ Found strategy file: {strategy_file}")
    
    content = strategy_file.read_text(encoding="utf-8")
    
    # Check for key sections
    checks = {
        "🗣️ MESSAGING IMPERATIVES": "🗣️ MESSAGING IMPERATIVES" in content,
        "MUST send 2-3 messages": "2-3" in content and "message" in content.lower(),
        "SEND MESSAGE examples": "SEND MESSAGE" in content or "MSG" in content,
        "Constant messaging emphasis": "MUST SEND MESSAGES EVERY TURN" in content or "CONSTANTLY" in content,
        "SEER section": "IF YOU'RE A SEER" in content,
        "WOLF section": "IF YOU'RE A WOLF" in content,
        "Role voting section": "YOUR ROLE - VOTING" in content,
        "Day-by-day examples": "Day 1" in content and "Day 2" in content,
    }
    
    print("\n✅ Checking key sections:")
    all_pass = True
    for check, found in checks.items():
        status = "✓" if found else "✗"
        print(f"   {status} {check}")
        if not found:
            all_pass = False
    
    if not all_pass:
        print("\n⚠️  Some sections missing from strategy file!")
        return False
    
    print("\n✅ Strategy file looks perfect!")
    
    # Show TLDR section
    print("\n📋 TLDR Section Preview:")
    if "## TLDR" in content:
        tldr_start = content.find("## TLDR")
        # Find the next ## to get end of section
        tldr_end = content.find("\n## ", tldr_start + 1)
        if tldr_end == -1:
            tldr_end = len(content)
        tldr_section = content[tldr_start:min(tldr_end, tldr_start + 1000)]
        print(tldr_section)
    
    return True


def show_key_messaging_rules():
    """Extract and show key messaging rules from strategy."""
    
    print("\n" + "="*70)
    print("🗣️  KEY MESSAGING RULES (From Strategy File)")
    print("="*70)
    
    strategy_file = Path(__file__).parent / "examples" / "werewolf_strategy.md"
    content = strategy_file.read_text(encoding="utf-8")
    
    # Find messaging imperatives section
    if "🗣️ MESSAGING IMPERATIVES" in content:
        start = content.find("🗣️ MESSAGING IMPERATIVES")
        end = content.find("\n## ", start + 1)
        if end == -1:
            end = len(content)
        section = content[start:end]
        
        # Extract first few lines
        lines = section.split('\n')[:30]
        print("\n" + "\n".join(lines))
    
    return True


def main():
    """Run all checks."""
    
    # Load .env
    load_dotenv()
    
    print("\n" + "="*70)
    print("WEREWOLF AGENT MESSAGING VERIFICATION")
    print("="*70)
    
    # Check environment
    if os.getenv("OPENAI_API_KEY"):
        api_key = os.getenv("OPENAI_API_KEY")
        masked = api_key[:20] + "..." + api_key[-10:]
        print(f"\n✅ OPENAI_API_KEY is set ({masked})")
    else:
        print("\n⚠️  WARNING: OPENAI_API_KEY not set")
        print("   Set it in .env or environment to run real games")
    
    # Check strategy file
    if not check_strategy_file():
        print("\n❌ Strategy file check failed")
        return 1
    
    # Show key messaging rules
    if not show_key_messaging_rules():
        print("\n❌ Failed to extract messaging rules")
        return 1
    
    print("\n" + "="*70)
    print("✅ ALL CHECKS PASSED - STRATEGY IS READY!")
    print("="*70)
    print("\n🎯 Summary:")
    print("   ✅ Strategy file has messaging imperatives")
    print("   ✅ MUST send 2-3 messages per round emphasized")
    print("   ✅ Day-by-day examples included")
    print("   ✅ SEER and WOLF sections with messaging guidance")
    
    print("\n💡 Next step: Run a practice Werewolf game!")
    print("   " + "-"*60)
    print("   python -m agent --match --agent examples.werewolf_llm_agent")
    print("   " + "-"*60)
    print("\n   This will find a Werewolf match and run your agent.")
    print("   Watch the game output to verify agents are discussing!")
    
    print("\n📚 Or run with the advanced agent:")
    print("   " + "-"*60)
    print("   python -m agent --match --agent examples.werewolf_advanced_llm_agent")
    print("   " + "-"*60)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

