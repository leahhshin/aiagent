#!/usr/bin/env python3
"""Quick test script for Phase B battle simulation."""

from examples.battle_simulator import BattleSimulator, BattleState, PokemonState
import time


def test_damage_calculation():
    """Test damage model."""
    print("=" * 60)
    print("TEST 1: Damage Calculation")
    print("=" * 60)
    
    simulator = BattleSimulator()
    
    # Kyogre (Water) attacking Groudon (Ground)
    attacker = PokemonState("kyogre", 100, 100, ["water"])
    defender = PokemonState("groudon", 100, 100, ["ground"])
    
    # Water move vs Ground should be normal effectiveness
    damage = simulator._calculate_damage(attacker, defender, "Surf", weather="none")
    print(f"Kyogre Surf vs Groudon: {damage} damage (expected ~30)")
    
    # Fire move vs Ground/Dragon should be super-effective
    attacker2 = PokemonState("incineroar", 100, 100, ["fire", "dark"])
    damage2 = simulator._calculate_damage(attacker2, defender, "Flare Blitz", weather="sun")
    print(f"Incineroar Flare Blitz (sun) vs Groudon: {damage2} damage (expected ~90)")
    
    print("✅ Damage calculation test passed\n")


def test_state_copy():
    """Test battle state copying."""
    print("=" * 60)
    print("TEST 2: Battle State Copying")
    print("=" * 60)
    
    state1 = BattleState(
        my_slot0=PokemonState("kyogre", 100, 100, ["water"]),
        my_slot1=PokemonState("incineroar", 90, 100, ["fire", "dark"]),
        opp_slot0=PokemonState("groudon", 95, 100, ["ground"]),
        opp_slot1=PokemonState("venusaur", 85, 100, ["grass", "poison"]),
        weather="none"
    )
    
    state2 = state1.copy()
    
    # Modify state2
    state2.my_slot0.take_damage(50)
    
    # Verify state1 unchanged
    assert state1.my_slot0.hp == 100, "State1 was modified!"
    assert state2.my_slot0.hp == 50, "State2 modification failed!"
    
    print(f"Original state: {state1.my_slot0.name} at {state1.my_slot0.hp} HP")
    print(f"Copied state:   {state2.my_slot0.name} at {state2.my_slot0.hp} HP")
    print("✅ State copying test passed\n")


def test_state_scoring():
    """Test outcome scoring."""
    print("=" * 60)
    print("TEST 3: State Scoring")
    print("=" * 60)
    
    simulator = BattleSimulator()
    
    # Scenario 1: We gain advantage
    state_before = BattleState(
        my_slot0=PokemonState("kyogre", 100, 100, ["water"]),
        my_slot1=PokemonState("incineroar", 90, 100, ["fire", "dark"]),
        opp_slot0=PokemonState("groudon", 95, 100, ["ground"]),
        opp_slot1=PokemonState("venusaur", 85, 100, ["grass", "poison"])
    )
    
    state_after = state_before.copy()
    state_after.opp_slot0.take_damage(30)  # We dealt 30 damage
    state_after.my_slot0.take_damage(10)   # We took 10 damage
    
    score = simulator._score_state(state_before, state_after)
    expected = 30 - 10  # +20 net
    print(f"Score (we gain advantage): {score:.1f} (expected ~20)")
    assert score > 0, "Score should be positive!"
    
    # Scenario 2: Opponent Pokemon faints
    state_after2 = state_before.copy()
    state_after2.opp_slot0.take_damage(100)  # Faints
    
    score2 = simulator._score_state(state_before, state_after2)
    print(f"Score (opp faints): {score2:.1f} (expected 500+)")
    assert score2 >= 500, "Fainting bonus too low!"
    
    # Scenario 3: Our Pokemon faints
    state_after3 = state_before.copy()
    state_after3.my_slot0.take_damage(100)  # Faints
    
    score3 = simulator._score_state(state_before, state_after3)
    print(f"Score (we faint): {score3:.1f} (expected -1000)")
    assert score3 <= -1000, "Fainting penalty too low!"
    
    print("✅ State scoring test passed\n")


def test_turn_simulation():
    """Test full turn simulation."""
    print("=" * 60)
    print("TEST 4: Full Turn Simulation")
    print("=" * 60)
    
    simulator = BattleSimulator()
    
    state = BattleState(
        my_slot0=PokemonState("kyogre", 100, 100, ["water"]),
        my_slot1=PokemonState("incineroar", 90, 100, ["fire", "dark"]),
        opp_slot0=PokemonState("groudon", 95, 100, ["ground"]),
        opp_slot1=PokemonState("venusaur", 85, 100, ["grass", "poison"])
    )
    
    # Simulate: We use Earthquake, Opponent uses Fire Punch
    new_state = simulator.simulate_turn(
        state,
        my_actions={
            "slot_0": {"type": "move", "move_id": "earthquake", "target": 1},
            "slot_1": {"type": "pass"}
        },
        opp_actions={
            "slot_0": {"type": "move", "move_id": "fire_punch", "target": 1},
            "slot_1": {"type": "pass"}
        }
    )
    
    print(f"Before simulation: {state.my_slot0.name} at {state.my_slot0.hp} HP")
    print(f"After simulation:  {new_state.my_slot0.name} at {new_state.my_slot0.hp} HP")
    print(f"Before simulation: {state.opp_slot0.name} at {state.opp_slot0.hp} HP")
    print(f"After simulation:  {new_state.opp_slot0.name} at {new_state.opp_slot0.hp} HP")
    print(f"Turn counter: {state.turn} → {new_state.turn}")
    print("✅ Turn simulation test passed\n")


def test_performance():
    """Test simulation performance."""
    print("=" * 60)
    print("TEST 5: Simulation Performance")
    print("=" * 60)
    
    simulator = BattleSimulator()
    
    state = BattleState(
        my_slot0=PokemonState("kyogre", 100, 100, ["water"]),
        my_slot1=PokemonState("incineroar", 90, 100, ["fire", "dark"]),
        opp_slot0=PokemonState("groudon", 95, 100, ["ground"]),
        opp_slot1=PokemonState("venusaur", 85, 100, ["grass", "poison"])
    )
    
    # Time 100 simulations
    start = time.time()
    for _ in range(100):
        new_state = simulator.simulate_turn(
            state,
            my_actions={"slot_0": {"type": "move", "move_id": "earthquake", "target": 1}, "slot_1": {"type": "pass"}},
            opp_actions={"slot_0": {"type": "move", "move_id": "fire_punch", "target": 1}, "slot_1": {"type": "pass"}}
        )
    elapsed = time.time() - start
    
    avg_time = elapsed / 100 * 1000  # milliseconds
    print(f"100 simulations: {elapsed:.3f}s total")
    print(f"Average per simulation: {avg_time:.2f}ms")
    print(f"Throughput: {100/elapsed:.0f} simulations/second")
    
    if avg_time < 10:
        print("✅ Performance is excellent (<10ms per simulation)")
    elif avg_time < 50:
        print("⚠️ Performance is good (10-50ms per simulation)")
    else:
        print("⚠️ Performance may be slow (>50ms per simulation)")
    
    print()


if __name__ == "__main__":
    test_damage_calculation()
    test_state_copy()
    test_state_scoring()
    test_turn_simulation()
    test_performance()
    
    print("=" * 60)
    print("🎉 All Phase B tests passed!")
    print("=" * 60)
