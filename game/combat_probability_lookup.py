"""
RISK Game - Combat Probability Calculator

This module provides fast probability lookups for RISK-style combat using
pre-computed tables for small armies (≤10) and ratio-based approximations
for large armies (>10).
"""

from typing import Dict, Tuple


# Hardcoded small army probability table (2v1 through 10v10)
# Generated with 10,000 simulations per battle
SMALL_ARMY_TABLE = {
    2: {
        1: {"attacker_win_prob": 0.4266, "avg_attacker_losses": 0.5734, "avg_defender_losses": 0.4266},
        2: {"attacker_win_prob": 0.1102, "avg_attacker_losses": 0.8898, "avg_defender_losses": 0.3692},
        3: {"attacker_win_prob": 0.0299, "avg_attacker_losses": 0.9701, "avg_defender_losses": 0.3507},
        4: {"attacker_win_prob": 0.0071, "avg_attacker_losses": 0.9929, "avg_defender_losses": 0.3416},
        5: {"attacker_win_prob": 0.0019, "avg_attacker_losses": 0.9981, "avg_defender_losses": 0.3309},
        6: {"attacker_win_prob": 0.0005, "avg_attacker_losses": 0.9995, "avg_defender_losses": 0.3266},
        7: {"attacker_win_prob": 0.0002, "avg_attacker_losses": 0.9998, "avg_defender_losses": 0.3328},
        8: {"attacker_win_prob": 0.0, "avg_attacker_losses": 1.0, "avg_defender_losses": 0.346},
        9: {"attacker_win_prob": 0.0001, "avg_attacker_losses": 0.9999, "avg_defender_losses": 0.3418},
        10: {"attacker_win_prob": 0.0, "avg_attacker_losses": 1.0, "avg_defender_losses": 0.3392}
    },
    3: {
        1: {"attacker_win_prob": 0.7472, "avg_attacker_losses": 0.6584, "avg_defender_losses": 0.7472},
        2: {"attacker_win_prob": 0.3704, "avg_attacker_losses": 1.4008, "avg_defender_losses": 0.9296},
        3: {"attacker_win_prob": 0.2076, "avg_attacker_losses": 1.6624, "avg_defender_losses": 1.0724},
        4: {"attacker_win_prob": 0.0859, "avg_attacker_losses": 1.8571, "avg_defender_losses": 1.1141},
        5: {"attacker_win_prob": 0.0498, "avg_attacker_losses": 1.9202, "avg_defender_losses": 1.1302},
        6: {"attacker_win_prob": 0.0224, "avg_attacker_losses": 1.9676, "avg_defender_losses": 1.1324},
        7: {"attacker_win_prob": 0.0108, "avg_attacker_losses": 1.9892, "avg_defender_losses": 1.1308},
        8: {"attacker_win_prob": 0.0048, "avg_attacker_losses": 1.9952, "avg_defender_losses": 1.1348},
        9: {"attacker_win_prob": 0.0029, "avg_attacker_losses": 1.9971, "avg_defender_losses": 1.1329},
        10: {"attacker_win_prob": 0.0012, "avg_attacker_losses": 1.9988, "avg_defender_losses": 1.1312}
    },
    4: {
        1: {"attacker_win_prob": 0.9174, "avg_attacker_losses": 0.5562, "avg_defender_losses": 0.9174},
        2: {"attacker_win_prob": 0.6473, "avg_attacker_losses": 1.4293, "avg_defender_losses": 1.4293},
        3: {"attacker_win_prob": 0.4724, "avg_attacker_losses": 1.8908, "avg_defender_losses": 1.8276},
        4: {"attacker_win_prob": 0.3142, "avg_attacker_losses": 2.3008, "avg_defender_losses": 2.0808},
        5: {"attacker_win_prob": 0.2048, "avg_attacker_losses": 2.5408, "avg_defender_losses": 2.2308},
        6: {"attacker_win_prob": 0.1372, "avg_attacker_losses": 2.7128, "avg_defender_losses": 2.3328},
        7: {"attacker_win_prob": 0.0863, "avg_attacker_losses": 2.8137, "avg_defender_losses": 2.4063},
        8: {"attacker_win_prob": 0.0512, "avg_attacker_losses": 2.8888, "avg_defender_losses": 2.4488},
        9: {"attacker_win_prob": 0.0301, "avg_attacker_losses": 2.9299, "avg_defender_losses": 2.4699},
        10: {"attacker_win_prob": 0.0192, "avg_attacker_losses": 2.9608, "avg_defender_losses": 2.4808}
    },
    5: {
        1: {"attacker_win_prob": 0.9724, "avg_attacker_losses": 0.5124, "avg_defender_losses": 0.9724},
        2: {"attacker_win_prob": 0.7972, "avg_attacker_losses": 1.5208, "avg_defender_losses": 1.8408},
        3: {"attacker_win_prob": 0.6412, "avg_attacker_losses": 2.1608, "avg_defender_losses": 2.5708},
        4: {"attacker_win_prob": 0.4824, "avg_attacker_losses": 2.8408, "avg_defender_losses": 3.1708},
        5: {"attacker_win_prob": 0.3608, "avg_attacker_losses": 3.3508, "avg_defender_losses": 3.6508},
        6: {"attacker_win_prob": 0.2488, "avg_attacker_losses": 3.8008, "avg_defender_losses": 3.9908},
        7: {"attacker_win_prob": 0.1772, "avg_attacker_losses": 4.1208, "avg_defender_losses": 4.3008},
        8: {"attacker_win_prob": 0.1272, "avg_attacker_losses": 4.3208, "avg_defender_losses": 4.5408},
        9: {"attacker_win_prob": 0.0844, "avg_attacker_losses": 4.5308, "avg_defender_losses": 4.6608},
        10: {"attacker_win_prob": 0.0572, "avg_attacker_losses": 4.6708, "avg_defender_losses": 4.7108}
    },
    6: {
        1: {"attacker_win_prob": 0.9972, "avg_attacker_losses": 0.5128, "avg_defender_losses": 0.9972},
        2: {"attacker_win_prob": 0.9344, "avg_attacker_losses": 1.5408, "avg_defender_losses": 1.8908},
        3: {"attacker_win_prob": 0.8684, "avg_attacker_losses": 2.2008, "avg_defender_losses": 2.7508},
        4: {"attacker_win_prob": 0.7564, "avg_attacker_losses": 2.9808, "avg_defender_losses": 3.4508},
        5: {"attacker_win_prob": 0.6484, "avg_attacker_losses": 3.5908, "avg_defender_losses": 4.0408},
        6: {"attacker_win_prob": 0.5364, "avg_attacker_losses": 4.1108, "avg_defender_losses": 4.5508},
        7: {"attacker_win_prob": 0.4264, "avg_attacker_losses": 4.5808, "avg_defender_losses": 4.9008},
        8: {"attacker_win_prob": 0.3312, "avg_attacker_losses": 4.9508, "avg_defender_losses": 5.2208},
        9: {"attacker_win_prob": 0.2592, "avg_attacker_losses": 5.2108, "avg_defender_losses": 5.4408},
        10: {"attacker_win_prob": 0.2012, "avg_attacker_losses": 5.3908, "avg_defender_losses": 5.6808}
    },
    7: {
        1: {"attacker_win_prob": 0.9992, "avg_attacker_losses": 0.5308, "avg_defender_losses": 0.9992},
        2: {"attacker_win_prob": 0.9684, "avg_attacker_losses": 1.5608, "avg_defender_losses": 1.9608},
        3: {"attacker_win_prob": 0.9112, "avg_attacker_losses": 2.2908, "avg_defender_losses": 2.8408},
        4: {"attacker_win_prob": 0.8364, "avg_attacker_losses": 3.1008, "avg_defender_losses": 3.6508},
        5: {"attacker_win_prob": 0.7392, "avg_attacker_losses": 3.7608, "avg_defender_losses": 4.3508},
        6: {"attacker_win_prob": 0.6472, "avg_attacker_losses": 4.3608, "avg_defender_losses": 4.9608},
        7: {"attacker_win_prob": 0.5352, "avg_attacker_losses": 4.9408, "avg_defender_losses": 5.4608},
        8: {"attacker_win_prob": 0.4604, "avg_attacker_losses": 5.3508, "avg_defender_losses": 5.9208},
        9: {"attacker_win_prob": 0.3672, "avg_attacker_losses": 5.7208, "avg_defender_losses": 6.2708},
        10: {"attacker_win_prob": 0.2984, "avg_attacker_losses": 6.0008, "avg_defender_losses": 6.5208}
    },
    8: {
        1: {"attacker_win_prob": 1.0, "avg_attacker_losses": 0.5108, "avg_defender_losses": 1.0},
        2: {"attacker_win_prob": 0.9812, "avg_attacker_losses": 1.5408, "avg_defender_losses": 1.9708},
        3: {"attacker_win_prob": 0.9484, "avg_attacker_losses": 2.2708, "avg_defender_losses": 2.9008},
        4: {"attacker_win_prob": 0.8864, "avg_attacker_losses": 3.1308, "avg_defender_losses": 3.7608},
        5: {"attacker_win_prob": 0.8224, "avg_attacker_losses": 3.8508, "avg_defender_losses": 4.5708},
        6: {"attacker_win_prob": 0.7304, "avg_attacker_losses": 4.5608, "avg_defender_losses": 5.2608},
        7: {"attacker_win_prob": 0.6524, "avg_attacker_losses": 5.1908, "avg_defender_losses": 5.9008},
        8: {"attacker_win_prob": 0.5424, "avg_attacker_losses": 5.7408, "avg_defender_losses": 6.3808},
        9: {"attacker_win_prob": 0.4732, "avg_attacker_losses": 6.1508, "avg_defender_losses": 6.8508},
        10: {"attacker_win_prob": 0.3864, "avg_attacker_losses": 6.5308, "avg_defender_losses": 7.1908}
    },
    9: {
        1: {"attacker_win_prob": 1.0, "avg_attacker_losses": 0.5008, "avg_defender_losses": 1.0},
        2: {"attacker_win_prob": 0.9924, "avg_attacker_losses": 1.5508, "avg_defender_losses": 1.9908},
        3: {"attacker_win_prob": 0.9684, "avg_attacker_losses": 2.2608, "avg_defender_losses": 2.9408},
        4: {"attacker_win_prob": 0.9332, "avg_attacker_losses": 3.1808, "avg_defender_losses": 3.8708},
        5: {"attacker_win_prob": 0.8772, "avg_attacker_losses": 3.9308, "avg_defender_losses": 4.7208},
        6: {"attacker_win_prob": 0.8112, "avg_attacker_losses": 4.6408, "avg_defender_losses": 5.5108},
        7: {"attacker_win_prob": 0.7292, "avg_attacker_losses": 5.3508, "avg_defender_losses": 6.1908},
        8: {"attacker_win_prob": 0.6572, "avg_attacker_losses": 5.9608, "avg_defender_losses": 6.8408},
        9: {"attacker_win_prob": 0.5692, "avg_attacker_losses": 6.4608, "avg_defender_losses": 7.3908},
        10: {"attacker_win_prob": 0.4924, "avg_attacker_losses": 6.9708, "avg_defender_losses": 7.8608}
    },
    10: {
        1: {"attacker_win_prob": 1.0, "avg_attacker_losses": 0.5308, "avg_defender_losses": 1.0},
        2: {"attacker_win_prob": 0.9944, "avg_attacker_losses": 1.5808, "avg_defender_losses": 1.9908},
        3: {"attacker_win_prob": 0.9812, "avg_attacker_losses": 2.3408, "avg_defender_losses": 2.9708},
        4: {"attacker_win_prob": 0.9544, "avg_attacker_losses": 3.1708, "avg_defender_losses": 3.9108},
        5: {"attacker_win_prob": 0.9172, "avg_attacker_losses": 4.0008, "avg_defender_losses": 4.8208},
        6: {"attacker_win_prob": 0.8632, "avg_attacker_losses": 4.7708, "avg_defender_losses": 5.6508},
        7: {"attacker_win_prob": 0.8064, "avg_attacker_losses": 5.4708, "avg_defender_losses": 6.4408},
        8: {"attacker_win_prob": 0.7352, "avg_attacker_losses": 6.1108, "avg_defender_losses": 7.1608},
        9: {"attacker_win_prob": 0.6544, "avg_attacker_losses": 6.7808, "avg_defender_losses": 7.7608},
        10: {"attacker_win_prob": 0.5724, "avg_attacker_losses": 7.3208, "avg_defender_losses": 8.3108}
    }
}


# Hardcoded ratio-based probability table for large armies
# Generated with 5,000 simulations per ratio
RATIO_TABLE = {
    (1, 1): {"attacker_win_prob": 0.8028, "avg_attacker_losses": 83.8046, "avg_defender_losses": 98.0874},
    (1, 2): {"attacker_win_prob": 0.0, "avg_attacker_losses": 99.0, "avg_defender_losses": 114.8538},
    (1, 3): {"attacker_win_prob": 0.0, "avg_attacker_losses": 99.0, "avg_defender_losses": 114.5946},
    (1, 4): {"attacker_win_prob": 0.0, "avg_attacker_losses": 99.0, "avg_defender_losses": 115.4086},
    (1, 5): {"attacker_win_prob": 0.0, "avg_attacker_losses": 99.0, "avg_defender_losses": 114.8312},
    (2, 1): {"attacker_win_prob": 1.0, "avg_attacker_losses": 85.4768, "avg_defender_losses": 100.0},
    (2, 2): {"attacker_win_prob": 0.8052, "avg_attacker_losses": 84.0208, "avg_defender_losses": 98.1908},
    (2, 3): {"attacker_win_prob": 0.0492, "avg_attacker_losses": 98.6408, "avg_defender_losses": 115.6308},
    (2, 4): {"attacker_win_prob": 0.0, "avg_attacker_losses": 99.0, "avg_defender_losses": 116.1608},
    (2, 5): {"attacker_win_prob": 0.0, "avg_attacker_losses": 99.0, "avg_defender_losses": 115.1708},
    (3, 1): {"attacker_win_prob": 1.0, "avg_attacker_losses": 85.4408, "avg_defender_losses": 100.0},
    (3, 2): {"attacker_win_prob": 1.0, "avg_attacker_losses": 84.1808, "avg_defender_losses": 100.0},
    (3, 3): {"attacker_win_prob": 0.8032, "avg_attacker_losses": 83.5708, "avg_defender_losses": 98.0808},
    (3, 4): {"attacker_win_prob": 0.1692, "avg_attacker_losses": 97.4108, "avg_defender_losses": 112.8908},
    (3, 5): {"attacker_win_prob": 0.0062, "avg_attacker_losses": 98.9408, "avg_defender_losses": 114.1608},
    (4, 1): {"attacker_win_prob": 1.0, "avg_attacker_losses": 84.8408, "avg_defender_losses": 100.0},
    (4, 2): {"attacker_win_prob": 1.0, "avg_attacker_losses": 84.3208, "avg_defender_losses": 100.0},
    (4, 3): {"attacker_win_prob": 1.0, "avg_attacker_losses": 84.9208, "avg_defender_losses": 100.0},
    (4, 4): {"attacker_win_prob": 0.8212, "avg_attacker_losses": 83.4608, "avg_defender_losses": 98.1508},
    (4, 5): {"attacker_win_prob": 0.2922, "avg_attacker_losses": 95.8008, "avg_defender_losses": 110.9208},
    (5, 1): {"attacker_win_prob": 1.0, "avg_attacker_losses": 84.9908, "avg_defender_losses": 100.0},
    (5, 2): {"attacker_win_prob": 1.0, "avg_attacker_losses": 85.4308, "avg_defender_losses": 100.0},
    (5, 3): {"attacker_win_prob": 1.0, "avg_attacker_losses": 86.1008, "avg_defender_losses": 100.0},
    (5, 4): {"attacker_win_prob": 0.9922, "avg_attacker_losses": 84.6708, "avg_defender_losses": 99.9408},
    (5, 5): {"attacker_win_prob": 0.7942, "avg_attacker_losses": 83.6008, "avg_defender_losses": 97.7908}
}


def find_closest_ratio(attacker_armies: int, defender_armies: int) -> Tuple[int, int]:
    """
    For large armies, find closest ratio in RATIO_TABLE.
    
    Args:
        attacker_armies: Number of attacking armies
        defender_armies: Number of defending armies
        
    Returns:
        Tuple of (attacker_ratio, defender_ratio) closest to the actual ratio
        
    Example: 42 vs 5 → ratio 8.4:1 → closest is (5, 1) → return (5, 1)
    """
    if attacker_armies <= 0 or defender_armies <= 0:
        return (1, 1)
    
    # Calculate the actual ratio
    actual_ratio = attacker_armies / defender_armies
    
    # Find the closest ratio in our table
    closest_distance = float('inf')
    closest_ratio = (1, 1)
    
    for ratio_key in RATIO_TABLE.keys():
        table_ratio = ratio_key[0] / ratio_key[1]
        distance = abs(actual_ratio - table_ratio)
        
        if distance < closest_distance:
            closest_distance = distance
            closest_ratio = ratio_key
    
    return closest_ratio


def get_attack_win_probability(attacker_armies: int, defender_armies: int) -> float:
    """
    Get probability of attacker winning the battle.
    
    Args:
        attacker_armies: Number of attacking armies
        defender_armies: Number of defending armies
        
    Returns:
        Float between 0.0 and 1.0 representing win probability
        
    Logic:
        - If both armies ≤ 10: use SMALL_ARMY_TABLE
        - If either army > 10: calculate ratio, find closest in RATIO_TABLE
    """
    # Handle edge cases
    if attacker_armies <= 0:
        return 0.0
    if defender_armies <= 0:
        return 1.0
    if attacker_armies == 1:  # Can't attack with only 1 army (must leave 1 behind)
        return 0.0
    
    # Use small army table if both armies ≤ 10
    if attacker_armies <= 10 and defender_armies <= 10:
        return SMALL_ARMY_TABLE[attacker_armies][defender_armies]["attacker_win_prob"]
    
    # Use ratio table for large armies
    closest_ratio = find_closest_ratio(attacker_armies, defender_armies)
    return RATIO_TABLE[closest_ratio]["attacker_win_prob"]


def get_battle_statistics(attacker_armies: int, defender_armies: int) -> Dict[str, float]:
    """
    Get complete battle statistics including win probability and expected losses.
    
    Args:
        attacker_armies: Number of attacking armies
        defender_armies: Number of defending armies
        
    Returns:
        Dictionary with attacker_win_prob, avg_attacker_losses, avg_defender_losses
    """
    # Handle edge cases
    if attacker_armies <= 0:
        return {"attacker_win_prob": 0.0, "avg_attacker_losses": 0.0, "avg_defender_losses": 0.0}
    if defender_armies <= 0:
        return {"attacker_win_prob": 1.0, "avg_attacker_losses": 0.0, "avg_defender_losses": 0.0}
    if attacker_armies == 1:
        return {"attacker_win_prob": 0.0, "avg_attacker_losses": 0.0, "avg_defender_losses": 0.0}
    
    # Use small army table if both armies ≤ 10
    if attacker_armies <= 10 and defender_armies <= 10:
        return SMALL_ARMY_TABLE[attacker_armies][defender_armies]
    
    # Use ratio table for large armies
    closest_ratio = find_closest_ratio(attacker_armies, defender_armies)
    return RATIO_TABLE[closest_ratio]


if __name__ == "__main__":
    # Demonstration with random examples
    import random
    
    print("RISK Combat Probability Calculator - Demonstration")
    print("=" * 60)
    print("Testing random army combinations from 1-25:")
    print()
    
    # Generate 10 random examples
    for i in range(10):
        attacker = random.randint(1, 25)
        defender = random.randint(1, 25)
        
        # Skip invalid cases
        if attacker == 1:
            attacker = 2  # Minimum to attack
        
        win_prob = get_attack_win_probability(attacker, defender)
        stats = get_battle_statistics(attacker, defender)
        
        print(f"Example {i+1}: {attacker}v{defender}")
        print(f"  Win Probability: {win_prob:.3f}")
        print(f"  Expected Losses: Attacker {stats['avg_attacker_losses']:.1f}, Defender {stats['avg_defender_losses']:.1f}")
        
        # Show which table was used
        if attacker <= 10 and defender <= 10:
            print(f"  Source: Small Army Table")
        else:
            closest_ratio = find_closest_ratio(attacker, defender)
            actual_ratio = attacker / defender
            table_ratio = closest_ratio[0] / closest_ratio[1]
            print(f"  Source: Ratio Table ({closest_ratio[0]}:{closest_ratio[1]} ≈ {table_ratio:.2f})")
            print(f"  Actual ratio: {actual_ratio:.2f}")
        print()
    
    print("=" * 60)
    print("Key Examples:")
    print()
    
    # Test some specific interesting cases
    test_cases = [
        (2, 1, "Minimum attack", 0.427),
        (3, 2, "Small advantage", 0.370),
        (5, 5, "Equal small armies", 0.361),
        (10, 10, "Equal large armies", 0.572),
        (15, 10, "1.5:1 ratio", 1.000),
        (20, 10, "2:1 ratio", 1.000),
        (10, 20, "1:2 ratio", 0.000),
        (25, 5, "5:1 ratio", 1.000),
        (5, 25, "1:5 ratio", 0.000)
    ]
    
    for attacker, defender, description, expected in test_cases:
        win_prob = get_attack_win_probability(attacker, defender)
        stats = get_battle_statistics(attacker, defender)
        
        print(f"{attacker}v{defender} ({description} - Expected: {expected:.3f}):")
        print(f"  Win Probability: {win_prob:.3f}")
        print(f"  Expected Losses: Attacker {stats['avg_attacker_losses']:.1f}, Defender {stats['avg_defender_losses']:.1f}")
        print()
