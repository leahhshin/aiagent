#!/usr/bin/env python3
"""Test script to verify Pokemon and Werewolf agents load correctly.

Usage:
    python test_agents.py
"""

import sys
import importlib.util
from pathlib import Path


def test_agent_creation(agent_module_path: str, agent_name: str) -> bool:
    """Test that an agent module can be loaded and create_agent() works."""
    print(f"\n{'='*60}")
    print(f"Testing {agent_name}")
    print(f"{'='*60}")
    
    try:
        # Load the module
        spec = importlib.util.spec_from_file_location(agent_name, agent_module_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[agent_name] = module
        spec.loader.exec_module(module)
        
        print(f"✓ Module loaded successfully")
        
        # Check create_agent exists
        if not hasattr(module, 'create_agent'):
            print(f"✗ No create_agent function found")
            return False
        
        print(f"✓ create_agent function found")
        
        # Try to create an agent
        try:
            agent = module.create_agent()
            print(f"✓ Agent created successfully: {type(agent).__name__}")
        except Exception as e:
            # This might fail due to missing API key, but the function should exist
            if "OPENAI_API_KEY" in str(e) or "API key" in str(e).lower():
                print(f"✓ Agent creation attempted (API key not set, but function works)")
                print(f"  Note: Set OPENAI_API_KEY environment variable to use the agent")
                return True
            print(f"✗ Agent creation failed: {e}")
            return False
        
        # Check that agent has required methods
        required_methods = ['choose_action']
        for method in required_methods:
            if not hasattr(agent, method):
                print(f"✗ Missing required method: {method}")
                return False
            print(f"✓ Has method: {method}")
        
        print(f"\n✓ {agent_name} agent is valid!")
        return True
        
    except SyntaxError as e:
        print(f"✗ Syntax error in {agent_name}: {e}")
        return False
    except ImportError as e:
        print(f"✗ Import error in {agent_name}: {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error testing {agent_name}: {e}")
        return False


def main():
    repo_root = Path(__file__).parent.absolute()
    examples_dir = repo_root / "examples"
    
    print("Testing AltruAgent Tournament Agents")
    print("=" * 60)
    
    agents_to_test = [
        (examples_dir / "pokemon_agent.py", "pokemon_agent"),
        (examples_dir / "werewolf_agent.py", "werewolf_agent"),
    ]
    
    results = {}
    for agent_path, agent_name in agents_to_test:
        if not agent_path.exists():
            print(f"\n✗ Agent file not found: {agent_path}")
            results[agent_name] = False
        else:
            results[agent_name] = test_agent_creation(str(agent_path), agent_name)
    
    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    for agent_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {agent_name}")
    
    all_passed = all(results.values())
    if all_passed:
        print(f"\n✓ All agents tested successfully!")
        print("\nTo run agents in tournaments:")
        print("  python -m agent --tournament --agent examples.pokemon_agent")
        print("  python -m agent --tournament --agent examples.werewolf_agent")
        print("\nTo run agents in test matches:")
        print("  python -m agent --match --agent examples.pokemon_agent")
        print("  python -m agent --match --agent examples.werewolf_agent")
    else:
        print(f"\n✗ Some agents failed testing. Please review errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
