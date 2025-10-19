#!/usr/bin/env python3
"""
Script to generate ratio-based large army probability table for RISK Game

This script generates a probability table for large army battles using ratio-based
approximations. For each ratio (e.g., 2:1, 3:2), we simulate with larger armies that
maintain these ratios to get accurate probability estimates.
"""

import json
import time
from datetime import datetime
from typing import Dict, Tuple

# Handle both relative and absolute imports
try:
    from battle_resolution import simulate_battle_outcome
except ImportError:
    from game.battle_resolution import simulate_battle_outcome


def generate_ratio_table(num_simulations: int = 1000, large_army_size: int = 100, debug: bool = False) -> Dict[Tuple[int, int], Dict[str, float]]:
    """
    Generate ratio-based probability table for large army battles.
    
    Simulates battles with ratios from 1:1 to 5:5 using larger armies to get
    accurate probabilities that can be applied to any large battle with similar ratios.
    
    Args:
        num_simulations: Number of simulations per battle (default 10,000)
        large_army_size: Base size for scaling armies (default 100)
        
    Returns:
        Dictionary: RATIO_TABLE[(attacker_ratio, defender_ratio)] = probability_data
    """
    print(f"Generating ratio-based large army table with {num_simulations:,} simulations per ratio...")
    print(f"Using large army scaling with base size: {large_army_size}")
    print("This may take several minutes...")
    
    start_time = time.time()
    ratio_table = {}
    total_ratios = 0
    
    # Generate all ratio combinations from 1:1 to 5:5
    for attacker_ratio in range(1, 6):  # 1 to 5
        for defender_ratio in range(1, 6):  # 1 to 5
            total_ratios += 1
            ratio_key = (attacker_ratio, defender_ratio)
            
            # Scale armies to maintain ratio while using large numbers
            # For example: 2:3 ratio with base 100 → 67:100 (or 200:300)
            # We use the defender as the base and scale attacker accordingly
            if attacker_ratio >= defender_ratio:
                # Attacker has advantage or equal
                attacker_armies = large_army_size * attacker_ratio // defender_ratio
                defender_armies = large_army_size
            else:
                # Defender has advantage
                attacker_armies = large_army_size
                defender_armies = large_army_size * defender_ratio // attacker_ratio
            
            # Ensure minimum armies for meaningful simulation
            if debug:           
                print(f"  Simulating ratio {attacker_ratio}:{defender_ratio} ({total_ratios}/25) using {attacker_armies}v{defender_armies}...")
            
            ratio_start = time.time()
            result = simulate_battle_outcome(attacker_armies, defender_armies, num_simulations, debug)
            ratio_time = time.time() - ratio_start
            
            ratio_table[ratio_key] = result
            
            # Log progress
            win_prob = result["attacker_win_prob"]
            print(f"    Result: {win_prob:.3f} win prob, {ratio_time:.1f}s")
    
    total_time = time.time() - start_time
    print(f"\nRatio table generation complete!")
    print(f"Total ratios simulated: {total_ratios}")
    print(f"Total simulations: {total_ratios * num_simulations:,}")
    print(f"Total time: {total_time:.1f} seconds")
    print(f"Average time per ratio: {total_time/total_ratios:.1f} seconds")
    
    return ratio_table


def save_ratio_table(table: Dict[Tuple[int, int], Dict[str, float]], filename: str) -> None:
    """
    Save the ratio table to a JSON file.
    
    Args:
        table: The ratio table to save
        filename: Output filename
    """
    print(f"Saving ratio table to {filename}...")
    
    # Convert tuple keys to strings for JSON serialization
    json_table = {f"{k[0]}:{k[1]}": v for k, v in table.items()}
    
    with open(filename, 'w') as f:
        json.dump(json_table, f, indent=2)
    
    print(f"Ratio table saved successfully!")


def generate_log_report(table: Dict[Tuple[int, int], Dict[str, float]], 
                       num_simulations: int, 
                       generation_time: float) -> str:
    """
    Generate a detailed log report of the ratio table generation.
    
    Args:
        table: The generated ratio table
        num_simulations: Number of simulations used
        generation_time: Time taken to generate the table
        
    Returns:
        Formatted log report string
    """
    report = []
    report.append("=" * 80)
    report.append("RISK GAME - RATIO-BASED LARGE ARMY PROBABILITY TABLE GENERATION REPORT")
    report.append("=" * 80)
    report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"Simulations per ratio: {num_simulations:,}")
    report.append(f"Total generation time: {generation_time:.1f} seconds")
    report.append("")
    
    # Summary statistics
    report.append("SUMMARY STATISTICS:")
    report.append("-" * 40)
    
    win_probs = [v["attacker_win_prob"] for v in table.values()]
    
    report.append(f"Total ratio combinations: {len(win_probs)}")
    report.append(f"Average win probability: {sum(win_probs)/len(win_probs):.3f}")
    report.append(f"Minimum win probability: {min(win_probs):.3f}")
    report.append(f"Maximum win probability: {max(win_probs):.3f}")
    report.append("")
    
    # Detailed results table
    report.append("DETAILED RESULTS:")
    report.append("-" * 40)
    report.append("Format: Attacker:Defender Ratio = Win Probability (Avg Attacker Losses, Avg Defender Losses)")
    report.append("")
    
    for attacker_ratio in range(1, 6):
        for defender_ratio in range(1, 6):
            ratio_key = (attacker_ratio, defender_ratio)
            result = table[ratio_key]
            win_prob = result["attacker_win_prob"]
            att_losses = result["avg_attacker_losses"]
            def_losses = result["avg_defender_losses"]
            
            report.append(f"{attacker_ratio}:{defender_ratio} = {win_prob:.3f} ({att_losses:.2f}, {def_losses:.2f})")
    
    report.append("")
    report.append("=" * 80)
    report.append("")
    report.append("INTERPRETATION GUIDE:")
    report.append("-" * 40)
    report.append("- Ratios > 1.0 favor attacker (e.g., 2:1, 3:2)")
    report.append("- Ratios < 1.0 favor defender (e.g., 1:2, 2:3)")
    report.append("- Ratios = 1.0 are even (e.g., 1:1, 2:2)")
    report.append("- Due to RISK rules (leave 1 behind, ties to defender), attacker needs")
    report.append("  significant numerical advantage to have >50% win probability")
    report.append("")
    report.append("=" * 80)
    
    return "\n".join(report)


def main():
    """Main function to generate the ratio table and save results."""
    print("RISK Game - Ratio-Based Large Army Probability Table Generator")
    print("=" * 70)
    
    # Configuration
    num_simulations = 5000  # Sufficient accuracy
    large_army_size = 100  # Base size for scaling
    table_filename = "ratio_table.json"
    log_filename = "ratio_table_generation.log"
    
    # Generate the table
    start_time = time.time()
    table = generate_ratio_table(num_simulations, large_army_size, debug=False)
    generation_time = time.time() - start_time
    
    # Save table to JSON file
    save_ratio_table(table, table_filename)
    
    # Generate and save log report
    log_report = generate_log_report(table, num_simulations, generation_time)
    
    with open(log_filename, 'w') as f:
        f.write(log_report)
    
    print(f"\nLog report saved to {log_filename}")
    
    # Print summary to console
    print("\n" + "=" * 70)
    print("GENERATION COMPLETE!")
    print("=" * 70)
    print(f"Table saved to: {table_filename}")
    print(f"Log saved to: {log_filename}")
    print(f"Total time: {generation_time:.1f} seconds")
    print(f"Simulations per ratio: {num_simulations:,}")
    
    # Show some sample results
    print("\nSample Results (Key Ratios):")
    print("-" * 40)
    key_ratios = [(1, 1), (2, 1), (3, 2), (2, 3), (5, 4), (4, 5)]
    for ratio in key_ratios:
        if ratio in table:
            result = table[ratio]
            print(f"{ratio[0]}:{ratio[1]} = {result['attacker_win_prob']:.3f} win probability")


if __name__ == "__main__":
    main()

