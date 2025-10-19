# RISK Game - Smart AI Implementation Plan

## Current Codebase Structure
- **Army Allocation**: `game/army_calculator.py` - `calculate_base_armies()` function
- **Combat Resolution**: `game/game_state.py` - `attack()` method (lines 172-222)
- **AI System**: 
  - `game/ai_integration.py` - AI agent registration and integration
  - `game/random_ai.py` - Current random AI implementation
  - `game/action_generator.py` - Generates available actions
  - `game/ai_interface.py` - AI interface definitions
- **Combat Mechanics**: RISK-style dice rolling (max 3 attacker dice, max 2 defender dice)

---

## Task 2: Create Combat Probability Calculator
**New File**: `game/combat_probability.py`

### 2a. Simulate Small Army Battles (2v1 through 10v10)
- Create function `simulate_battle(attacker_count, defender_count, num_simulations=1000)`
- Use actual RISK dice rules from `game_state.py:attack()`:
  - Attacker rolls min(attacker_count, 3) dice
  - Defender rolls min(defender_count, 2) dice
  - Compare highest dice, ties go to defender
- Simulate each permutation 1,000 times
- Return: `{"attacker_win_prob": float, "avg_attacker_losses": float, "avg_defender_losses": float}`

### 2b. Generate Hardcoded Small Army Table
- Create function `generate_small_army_table()` that simulates all (a, d) where 2 ≤ a ≤ 10, 1 ≤ d ≤ 10
- Store results in nested dict: `SMALL_ARMY_TABLE[attacker][defender] = probability_data`
- This table will be hardcoded in the file for fast lookup
- **Note**: Single attacker (1v1, 1vN) cannot attack per RISK rules, so skip these

### 2c. Generate Ratio-Based Large Army Table
- For armies > 10, use ratio-based approximation
- Create table for ratios: (1v1) (1v2) (1v3) (1v4) (1v5) (2v1) (2v2) (2v3) (2v4) (2v5) (3v1) (3v2) (3v3) (3v4) (3v5) (4v1) (4v2) (4v3) (4v4) (4v5) (5v1) (5v2) (5v3) (5v4) (5v5)
- Simulate with larger armies that maintain these ratios (e.g., 100v20 for 5v1 ratio, 40v100 for 2v5 ratio etc)
- Store in `RATIO_TABLE[(attacker_ratio, defender_ratio)] = probability_data`

### 2d. Probability Lookup Function
```python
def get_attack_win_probability(attacker_armies, defender_armies) -> float:
    """
    Get probability of attacker winning the battle.
    
    - If both armies ≤ 10: use SMALL_ARMY_TABLE
    - If either army > 10: calculate ratio, find closest in RATIO_TABLE
    - Returns float between 0.0 and 1.0
    """
```

### 2e. Helper Function for Ratio Matching
```python
def find_closest_ratio(attacker_armies, defender_armies) -> tuple:
    """
    For large armies, find closest ratio in RATIO_TABLE.
    Example: 42 vs 5 → ratio 8.4:1 → closest is (5, 1) → return (5, 1)
    """
```

---

## Task 3: Create Strategic AI with Scoring System
**New File**: `game/strategic_ai.py`

### 3a. Attack Move Scoring
```python
def score_attack_move(from_territory, to_territory, game_state) -> float:
    """
    Score an attack move based on win probability.
    
    1. Get armies: attacker_armies = from_territory.armies - 1 (leave 1 behind)
    2. Get defender_armies = to_territory.armies
    3. win_prob = get_attack_win_probability(attacker_armies, defender_armies)
    4. Consider territory value (continent control, strategic position)
    5. Return composite score
    """
```

**Scoring factors**:
- Win probability (primary factor): weight 0.5
- Territory strategic value: weight 0.3 (from existing `ai_strategy.py`)
- Continent completion bonus: weight 0.2
- Penalty for risky attacks (< 30% win chance): -0.3

### 3b. Reinforcement Move Scoring
```python
def score_reinforcement_move(from_territory, to_territory, game_state) -> float:
    """
    Score a reinforcement move based on change in loss probability.
    
    For source territory (T1):
    1. Find largest adjacent enemy territory (T5)
    2. source_loss_start = 1 - get_attack_win_probability(T5.armies, T1.armies)
    3. source_loss_end = 1 - get_attack_win_probability(T5.armies, T1.armies - move_amount)
    
    For target territory (T2):
    4. Find largest adjacent enemy territory (T6)
    5. target_loss_start = 1 - get_attack_win_probability(T6.armies, T2.armies)
    6. target_loss_end = 1 - get_attack_win_probability(T6.armies, T2.armies + move_amount)
    
    Score calculation:
    7. total_loss_start = source_loss_start + target_loss_start
    8. total_loss_end = source_loss_end + target_loss_end
    9. score = total_loss_start - total_loss_end  (positive = improvement)
    
    Return score (higher = better move)
    """
```

### 3c. Strategic AI Class
```python
class StrategicAI:
    """
    Strategic AI that uses probability calculations.
    Follows same interface as RandomAI.
    """
    agent_id: str = "strategic_ai"
    agent_name: str = "Strategic AI"
    
    def get_move(self, game_state: GameState) -> Action:
        """
        1. Score all attack actions
        2. Score all reinforcement actions
        3. Choose best scoring action
        4. If no good actions (all scores < threshold), EndTurnAction()
        """
    
    def should_take_additional_action(self, game_state: GameState) -> bool:
        """
        Take additional action if:
        - Best available action has score > 0.3 (decent win chance)
        - Random chance 50% (less aggressive than random AI)
        """
```

---

## Task 4: Integrate Strategic AI into Game
**Modify**: `game/ai_integration.py`

### 4a. Import Strategic AI
```python
from .strategic_ai import StrategicAI
```

### 4b. Modify `setup_default_ai()` Method
```python
def setup_default_ai(self, num_ai_players: int = 1) -> None:
    """Set up AI players with random assignment of intelligence types"""
    import random
    
    self.ai_agents.clear()
    
    for i in range(num_ai_players):
        ai_id = f"ai{i + 1}"
        
        # Randomly choose AI type (50/50 split)
        if random.random() < 0.5:
            ai_agent = RandomAI(additional_action_chance=0.7)
            ai_agent.agent_id = ai_id
            ai_agent.agent_name = f"Random AI {i + 1}"
        else:
            ai_agent = StrategicAI()
            ai_agent.agent_id = ai_id
            ai_agent.agent_name = f"Strategic AI {i + 1}"
        
        self.register_ai_agent(ai_agent)
        print(f"  Created {ai_agent.agent_name}")
```
