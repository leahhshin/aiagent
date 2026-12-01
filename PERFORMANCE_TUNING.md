# Performance Optimization & Tuning Guide

## Real-Time Battle Timing

Your agent operates under **strict time constraints** in both VGC games. This guide helps you optimize decision-making speed.

---

## Time Budgets per Phase

### Draft Phase (~15s per pick)
```
LLM draft selection: 4s
Processing & fallback: 1s
Buffer: 10s (for GUIs, communication lag)
```

**Current optimization:** LLM with structured output for action_id selection.

### Team Preview (~90s total for 6→4 selection)
```
LLM team selection: 5s
Processing: 1s
Buffer: 84s (rarely bottleneck)
```

**Current optimization:** LLM scores 6-Pokemon combinations, extracts best 4.

### Battle Turns (~55s per turn, shared across 2 Pokemon)
```
Slot 0 decision: 25s max
Slot 1 decision: 25s max
Communication overhead: 5s
```

**Current stack:**
1. LLM (1-2s) → picks if available
2. Phase B simulation (8-15s) → runs if time permits
3. Heuristics (100ms) → always available

---

## Profiling Your Agent

### Enable Detailed Timing

Add to `pokemon_llm_agent.py` to track where time is spent:

```python
import time

class TimingContext:
    def __init__(self, name):
        self.name = name
        self.start = time.time()
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        elapsed = time.time() - self.start
        print(f"⏱️  {self.name}: {elapsed*1000:.1f}ms")

# In _handle_battle_move():
with TimingContext("Build options"):
    slot0_options = [...]

with TimingContext("Pick best action"):
    best_slot0 = self._pick_best_action_from_options(...)
```

### Expected Timing

```
Build options (parse observation):     10-50ms ✓
LLM decision (1 call, timeout 2s):   100-2000ms 
Simulation (10-30 scenarios):         500-5000ms
Heuristic scoring (10 options):       10-100ms ✓
Total per slot:                      500-5000ms ✓
Both slots:                          1-10s ✓
```

---

## Optimization Strategies

### 1. Reduce Simulation Scenarios

**Current:** Simulates against all opponent actions.

**Optimize:** Predict top 3 likely actions only.

```python
def _rank_actions_by_simulation(...):
    opp_actions = self.simulator.predict_opponent_actions(...)
    
    # Limit to top 3 most likely
    for opp_action in opp_actions[:3]:  # Already does this
        new_state = self.simulator.simulate_turn(...)
```

**Impact:** 3x faster simulations (1-2s instead of 3-6s).

### 2. Cache Type Effectiveness Lookups

**Current:** Looks up Pokemon types every call.

**Optimize:** Cache results for 6 active Pokemon.

```python
class PokemonLLMAgent:
    def __init__(self):
        self._type_cache = {}  # name → [types]
    
    def _get_pokemon_types(self, name: str) -> list[str]:
        if name in self._type_cache:
            return self._type_cache[name]
        
        types = get_pokemon_types(name)
        self._type_cache[name] = types
        return types
```

**Impact:** 10-50ms saved per turn (negligible for simulation but adds up).

### 3. Early Exit from Simulation

Stop simulating if one option is clearly best:

```python
best_score = -999999

for i, option in enumerate(options):
    if time.time() - start_time > time_budget * 0.7:
        print(f"⏱️  Time budget exceeded, stopping early at option {i}")
        break
    
    # Only continue if this option could beat current best
    if option_type == "pass" and best_score > 50:
        continue  # Skip obviously bad options
    
    score = evaluate_option(option)
    if score > best_score:
        best_score = score
```

**Impact:** 20-30% faster on average (skips weak options early).

### 4. Simplify Damage Model

**Current:** Looks up full type effectiveness for each damage calc.

**Optimize:** Use simplified formula for common matchups.

```python
def _calculate_damage(...):
    # Fast path: check cache first
    cache_key = (attacker_type, defender_type, move_name)
    if cache_key in self._damage_cache:
        return self._damage_cache[cache_key]
    
    # Slow path: full calculation
    damage = self._calculate_damage_full(...)
    self._damage_cache[cache_key] = damage
    return damage
```

**Impact:** 50-100ms saved if using many repeated matchups.

---

## Fallback Hierarchy

If simulation is slow on your hardware, disable it:

```python
def _pick_best_action_from_options(..., slot_num: int):
    # Skip Phase B on slow machines
    SKIP_SIMULATION = False  # Set to True to disable
    
    if self.provider:
        llm_choice = self._get_llm_battle_move_from_options(...)
        if llm_choice:
            return llm_choice
    
    if not SKIP_SIMULATION and time_budget >= 10:
        sim_choice = self._rank_actions_by_simulation(...)
        if sim_choice:
            return sim_choice
    
    # Always falls back to heuristics
    best_score = -999
    best_option = options[0]
    for option in options:
        score = self._score_option(option, ...)
        if score > best_score:
            best_score = score
            best_option = option
    
    return best_option.get("action")
```

---

## Tournament Day Checklist

Before the tournament:

- [ ] Run 10 test matches, track timing logs
- [ ] Measure average decision time per turn
- [ ] Verify no timeout errors occur
- [ ] Check LLM response times under load
- [ ] Test with API rate limits (if any)
- [ ] Verify Phase B doesn't exceed time budget
- [ ] Have fallback (heuristics-only) version ready
- [ ] Monitor first-game logs for unexpected delays

### Pre-Match Setup

```bash
# Run once before tournament starts
python -c "
from examples.pokemon_llm_agent import create_agent
agent = create_agent()
print('✅ Agent initialized and ready')
print(f'   LLM provider: {agent.provider is not None}')
print(f'   Simulator: {agent.simulator is not None}')
"
```

---

## Hardware Considerations

### Simulation Performance by Machine

| Machine | Simulations/sec | Verdict |
|---------|-----------------|---------|
| Modern CPU (Intel i7+) | 100K+ | Excellent |
| Laptop (i5) | 50-100K | Good |
| Old CPU (i3/AMD Ryzen 3) | 20-50K | Adequate |
| Raspberry Pi | <1K | May need fallback |

For most machines, 1000-5000 simulations (~50-500ms) fits in turn budget.

---

## Monitoring in Production

### Add Telemetry

```python
class DecisionMetrics:
    def __init__(self):
        self.llm_times = []
        self.sim_times = []
        self.heuristic_times = []
        self.timeout_count = 0

metrics = DecisionMetrics()

def _pick_best_action_from_options(...):
    start = time.time()
    
    if use_llm:
        llm_start = time.time()
        choice = llm_decide()
        metrics.llm_times.append(time.time() - llm_start)
        return choice
    
    if use_simulation:
        sim_start = time.time()
        choice = simulation_decide()
        metrics.sim_times.append(time.time() - sim_start)
        return choice
    
    h_start = time.time()
    choice = heuristic_decide()
    metrics.heuristic_times.append(time.time() - h_start)
    return choice

# After each game
print(f"Average LLM time: {sum(metrics.llm_times)/len(metrics.llm_times)*1000:.1f}ms")
print(f"Average Sim time: {sum(metrics.sim_times)/len(metrics.sim_times)*1000:.1f}ms")
print(f"Average Heuristic time: {sum(metrics.heuristic_times)/len(metrics.heuristic_times)*1000:.1f}ms")
```

---

## Common Bottlenecks & Solutions

| Bottleneck | Symptom | Solution |
|-----------|---------|----------|
| LLM API slow | Decisions taking >3s | Switch to local model or increase timeout |
| Type lookups | Type_chart repeated calls | Cache in _type_cache dict |
| Damage calcs | Simulation slow (>10s) | Reduce scenarios or simplify damage |
| Observation parse | Build options taking >500ms | Pre-build common move sets |
| Network latency | Sporadic timeouts | Implement connection pooling |

---

## References

- **Timing details:** `GAMES.md` (turn structure, decision windows)
- **Current agent:** `examples/pokemon_llm_agent.py`
- **Simulator code:** `examples/battle_simulator.py`
- **Test script:** `test_phase_b.py` (includes performance test)
