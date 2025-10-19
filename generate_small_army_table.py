#!/usr/bin/env python3
"""
Script to generate high-accuracy small army probability table for RISK Game

This script generates a comprehensive probability table for small army battles
(2v1 through 10v10) with high simulation counts for accuracy, and outputs
detailed results to a log file.
"""

import json
import time
from datetime import datetime
from typing import Dict, Any

# Handle both relative and absolute imports
try:
    from battle_resolution import simulate_battle_outcome
except ImportError:
    from game.battle_resolution import simulate_battle_outcome


def generate_high_accuracy_table(num_simulations: int = 10000) -> Dict[int, Dict[int, Dict[str, float]]]:
    """
    Generate high-accuracy probability table for small army battles.
    
    Args:
        num_simulations: Number of simulations per battle (default 10,000)
        
    Returns:
        Nested dictionary: TABLE[attacker][defender] = probability_data
    """
    print(f"Generating high-accuracy small army table with {num_simulations:,} simulations per battle...")
    print("This may take several minutes...")
    
    start_time = time.time()
    table = {}
    total_battles = 0
    
    for attacker in range(2, 11):  # 2 to 10 attackers
        table[attacker] = {}
        for defender in range(1, 11):  # 1 to 10 defenders
            total_battles += 1
            print(f"  Simulating {attacker}v{defender} ({total_battles}/90)...")
            
            battle_start = time.time()
            result = simulate_battle_outcome(attacker, defender, num_simulations)
            battle_time = time.time() - battle_start
            
            table[attacker][defender] = result
            
            # Log progress
            win_prob = result["attacker_win_prob"]
            print(f"    Result: {win_prob:.3f} win prob, {battle_time:.1f}s")
    
    total_time = time.time() - start_time
    print(f"\nTable generation complete!")
    print(f"Total battles simulated: {total_battles}")
    print(f"Total simulations: {total_battles * num_simulations:,}")
    print(f"Total time: {total_time:.1f} seconds")
    print(f"Average time per battle: {total_time/total_battles:.1f} seconds")
    
    return table


def save_table_to_file(table: Dict[int, Dict[int, Dict[str, float]]], filename: str) -> None:
    """
    Save the probability table to a JSON file.
    
    Args:
        table: The probability table to save
        filename: Output filename
    """
    print(f"Saving table to {filename}...")
    
    with open(filename, 'w') as f:
        json.dump(table, f, indent=2)
    
    print(f"Table saved successfully!")


def generate_log_report(table: Dict[int, Dict[int, Dict[str, float]]], 
                       num_simulations: int, 
                       generation_time: float) -> str:
    """
    Generate a detailed log report of the table generation.
    
    Args:
        table: The generated probability table
        num_simulations: Number of simulations used
        generation_time: Time taken to generate the table
        
    Returns:
        Formatted log report string
    """
    report = []
    report.append("=" * 80)
    report.append("RISK GAME - SMALL ARMY PROBABILITY TABLE GENERATION REPORT")
    report.append("=" * 80)
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"Simulations per battle: {num_simulations:,}")
    report.append(f"Total generation time: {generation_time:.1f} seconds")
    report.append("")
    
    # Summary statistics
    report.append("SUMMARY STATISTICS:")
    report.append("-" * 40)
    
    win_probs = []
    for attacker in range(2, 11):
        for defender in range(1, 11):
            win_probs.append(table[attacker][defender]["attacker_win_prob"])
    
    report.append(f"Total battle combinations: {len(win_probs)}")
    report.append(f"Average win probability: {sum(win_probs)/len(win_probs):.3f}")
    report.append(f"Minimum win probability: {min(win_probs):.3f}")
    report.append(f"Maximum win probability: {max(win_probs):.3f}")
    report.append("")
    
    # Detailed results table
    report.append("DETAILED RESULTS:")
    report.append("-" * 40)
    report.append("Format: Attacker vs Defender = Win Probability (Avg Attacker Losses, Avg Defender Losses)")
    report.append("")
    
    for attacker in range(2, 11):
        for defender in range(1, 11):
            result = table[attacker][defender]
            win_prob = result["attacker_win_prob"]
            att_losses = result["avg_attacker_losses"]
            def_losses = result["avg_defender_losses"]
            
            report.append(f"{attacker:2d}v{defender:2d} = {win_prob:.3f} ({att_losses:.2f}, {def_losses:.2f})")
    
    report.append("")
    report.append("=" * 80)
    
    return "\n".join(report)


def main():
    """Main function to generate the table and save results."""
    print("RISK Game - Small Army Probability Table Generator")
    print("=" * 60)
    
    # Configuration
    num_simulations = 10000  # High accuracy
    table_filename = "small_army_table.json"
    log_filename = "small_army_generation.log"
    
    # Generate the table
    start_time = time.time()
    table = generate_high_accuracy_table(num_simulations)
    generation_time = time.time() - start_time
    
    # Save table to JSON file
    save_table_to_file(table, table_filename)
    
    # Generate and save log report
    log_report = generate_log_report(table, num_simulations, generation_time)
    
    with open(log_filename, 'w') as f:
        f.write(log_report)
    
    print(f"\nLog report saved to {log_filename}")
    
    # Print summary to console
    print("\n" + "=" * 60)
    print("GENERATION COMPLETE!")
    print("=" * 60)
    print(f"Table saved to: {table_filename}")
    print(f"Log saved to: {log_filename}")
    print(f"Total time: {generation_time:.1f} seconds")
    print(f"Simulations per battle: {num_simulations:,}")
    
    # Show some sample results
    print("\nSample Results:")
    print("-" * 30)
    for attacker in [3, 5, 7]:
        for defender in [2, 4, 6]:
            if defender <= attacker:  # Only show reasonable matchups
                result = table[attacker][defender]
                print(f"{attacker}v{defender}: {result['attacker_win_prob']:.3f} win probability")


if __name__ == "__main__":
    main()
