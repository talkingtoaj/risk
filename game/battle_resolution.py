"""
Battle Resolution Module for RISK Game

This module contains the core battle resolution logic that can be shared
between the main game and probability calculations.
"""

import random
from typing import Dict, Tuple


def resolve_single_round(attacking_armies: int, defending_armies: int) -> Dict[str, int]:
    """
    Resolve a single round of battle using RISK dice rules.
    
    Args:
        attacking_armies: Number of armies actually attacking (already accounting for leaving 1 behind)
        defending_armies: Number of defending armies
        
    Returns:
        Dictionary with:
        - attacker_losses: Number of armies lost by attacker
        - defender_losses: Number of armies lost by defender
        - attacker_rolls: List of attacker dice rolls (sorted descending)
        - defender_rolls: List of defender dice rolls (sorted descending)
    """
    # Determine number of dice to roll
    attacker_dice = min(attacking_armies, 3)  # Max 3 dice for attacker
    defender_dice = min(defending_armies, 2)  # Max 2 dice for defender
    
    # Roll dice (sorted in descending order)
    attacker_rolls = sorted([random.randint(1, 6) for _ in range(attacker_dice)], reverse=True)
    defender_rolls = sorted([random.randint(1, 6) for _ in range(defender_dice)], reverse=True)
    
    # Count losses
    attacker_losses = 0
    defender_losses = 0
    
    # Compare dice (ties go to defender)
    for i in range(min(len(attacker_rolls), len(defender_rolls))):
        if attacker_rolls[i] > defender_rolls[i]:
            defender_losses += 1
        else:
            attacker_losses += 1
    
    return {
        "attacker_losses": attacker_losses,
        "defender_losses": defender_losses,
        "attacker_rolls": attacker_rolls,
        "defender_rolls": defender_rolls
    }


def resolve_battle(attacker_armies: int, defender_armies: int) -> Dict[str, int]:
    """
    Resolve a single battle using RISK dice rules.
    
    Args:
        attacker_armies: Number of attacking armies (must leave 1 behind, so can roll min(armies-1, 3) dice)
        defender_armies: Number of defending armies
        
    Returns:
        Dictionary with:
        - attacker_losses: Number of armies lost by attacker
        - defender_losses: Number of armies lost by defender
        - attacker_rolls: List of attacker dice rolls (sorted descending)
        - defender_rolls: List of defender dice rolls (sorted descending)
    """
    # Determine number of dice to roll
    # Attacker must leave 1 army behind, so can only attack with (armies - 1)
    attacking_armies = attacker_armies - 1
    return resolve_single_round(attacking_armies, defender_armies)


def simulate_full_battle(attacker_armies: int, defender_armies: int, debug: bool = False) -> Dict[str, int]:
    """
    Simulate a complete battle (multiple rounds) until one side is eliminated.
    
    Args:
        attacker_armies: Number of attacking armies
        defender_armies: Number of defending armies
        
    Returns:
        Dictionary with:
        - attacker_won: 1 if attacker won, 0 if defender won
        - attacker_losses: Total armies lost by attacker
        - defender_losses: Total armies lost by defender
        - attacker_remaining: Armies remaining for attacker
        - defender_remaining: Armies remaining for defender
    """
    current_attackers = attacker_armies
    current_defenders = defender_armies
    total_attacker_losses = 0
    total_defender_losses = 0
    
    # Continue battle until one side is eliminated or attacker can't attack anymore
    # Attacker needs > 1 army to continue attacking (must leave 1 behind)
    while current_attackers > 1 and current_defenders > 0:
        if debug:
            print(f"  Current count: {current_attackers}v{current_defenders} - attacking...")
        # Use resolve_single_round with current armies (already accounting for leave 1 behind)
        battle_result = resolve_single_round(current_attackers - 1, current_defenders)
        
        current_attackers -= battle_result["attacker_losses"]
        current_defenders -= battle_result["defender_losses"]
        total_attacker_losses += battle_result["attacker_losses"]
        total_defender_losses += battle_result["defender_losses"]
    
    return {
        "attacker_won": 1 if current_defenders <= 0 else 0,
        "attacker_losses": total_attacker_losses,
        "defender_losses": total_defender_losses,
        "attacker_remaining": current_attackers,
        "defender_remaining": current_defenders
    }


def simulate_battle_outcome(attacker_armies: int, defender_armies: int, num_simulations: int = 1000, debug: bool = False) -> Dict[str, float]:
    """
    Simulate multiple complete battles to calculate probabilities.
    
    Args:
        attacker_armies: Number of attacking armies
        defender_armies: Number of defending armies
        num_simulations: Number of simulations to run
        
    Returns:
        Dictionary with:
        - attacker_win_prob: Probability attacker wins (0.0 to 1.0)
        - avg_attacker_losses: Average attacker losses per battle
        - avg_defender_losses: Average defender losses per battle
    """
    attacker_wins = 0
    total_attacker_losses = 0
    total_defender_losses = 0
    
    for _ in range(num_simulations):
        battle_result = simulate_full_battle(attacker_armies, defender_armies, debug)
        
        attacker_wins += battle_result["attacker_won"]
        total_attacker_losses += battle_result["attacker_losses"]
        total_defender_losses += battle_result["defender_losses"]
    
    return {
        "attacker_win_prob": attacker_wins / num_simulations,
        "avg_attacker_losses": total_attacker_losses / num_simulations,
        "avg_defender_losses": total_defender_losses / num_simulations
    }
