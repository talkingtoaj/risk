"""
Combat Probability Calculator for RISK Game

This module provides probability calculations for RISK-style combat,
including simulation functions and lookup tables for fast probability queries.
"""

from typing import Dict

# Handle both relative and absolute imports
try:
    from .battle_resolution import simulate_battle_outcome
except ImportError:
    from battle_resolution import simulate_battle_outcome


def simulate_battle(attacker_count: int, defender_count: int, num_simulations: int = 1000) -> Dict[str, float]:
    """
    Simulate a battle between attacker and defender armies using RISK dice rules.
    
    Args:
        attacker_count: Number of attacking armies
        defender_count: Number of defending armies  
        num_simulations: Number of simulations to run (default 1000)
        
    Returns:
        Dictionary with:
        - attacker_win_prob: Probability attacker wins (0.0 to 1.0)
        - avg_attacker_losses: Average attacker losses per battle
        - avg_defender_losses: Average defender losses per battle
    """
    return simulate_battle_outcome(attacker_count, defender_count, num_simulations)


def generate_small_army_table() -> Dict[int, Dict[int, Dict[str, float]]]:
    """
    Generate hardcoded probability table for small army battles.
    
    Simulates all combinations where 2 ≤ attacker ≤ 10 and 1 ≤ defender ≤ 10.
    Single attacker (1v1, 1vN) cannot attack per RISK rules, so these are skipped.
    
    Returns:
        Nested dictionary: SMALL_ARMY_TABLE[attacker][defender] = probability_data
    """
    print("Generating small army probability table...")
    small_army_table = {}
    
    for attacker in range(2, 11):  # 2 to 10 attackers
        small_army_table[attacker] = {}
        for defender in range(1, 11):  # 1 to 10 defenders
            print(f"  Simulating {attacker}v{defender}...")
            result = simulate_battle(attacker, defender, num_simulations=1000)
            small_army_table[attacker][defender] = result
    
    print("Small army table generation complete!")
    return small_army_table


# Generate the hardcoded table
SMALL_ARMY_TABLE = generate_small_army_table()


if __name__ == "__main__":
    # Test the simulation function
    print("Testing simulate_battle function:")
    test_result = simulate_battle(3, 2, 1000)
    print(f"3v2 battle: {test_result}")
    
    print("\nSmall Army Table Sample (3v2):")
    print(SMALL_ARMY_TABLE[3][2])
