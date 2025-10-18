"""
Army distribution logic for the battle game.
"""
import random
from typing import Dict, List, TYPE_CHECKING

if TYPE_CHECKING:
    from .game_state import GameState


def distribute_armies_randomly(player_id: str, total_armies: int, game_state: 'GameState') -> Dict[str, int]:
    """
    Randomly distribute armies among player's territories.
    
    Args:
        player_id: ID of the player receiving armies
        total_armies: Total number of armies to distribute
        game_state: Current game state
    
    Returns:
        Dict mapping territory_id -> armies_added
    
    Strategy:
        - Each territory gets at least 1 army if possible
        - Remaining armies are distributed randomly
        - If not enough armies for 1 per territory, distribute evenly
    """
    owned_territories = game_state.map.get_territories_by_owner(player_id)
    
    if not owned_territories:
        return {}
    
    territory_ids = [t.id for t in owned_territories]
    armies_per_territory = {}
    
    # If we have enough armies, give each territory at least 1 army
    if total_armies >= len(territory_ids):
        # Give each territory 1 army
        for territory_id in territory_ids:
            armies_per_territory[territory_id] = 1
        
        # Distribute remaining armies randomly
        remaining_armies = total_armies - len(territory_ids)
        for _ in range(remaining_armies):
            territory_id = random.choice(territory_ids)
            armies_per_territory[territory_id] += 1
    else:
        # Not enough armies for 1 per territory, distribute evenly
        armies_per_territory = {tid: 0 for tid in territory_ids}
        for i in range(total_armies):
            territory_id = territory_ids[i % len(territory_ids)]
            armies_per_territory[territory_id] += 1
    
    return armies_per_territory


def distribute_armies_strategically(player_id: str, total_armies: int, game_state: 'GameState') -> Dict[str, int]:
    """
    Strategically distribute armies based on continent control and borders.
    
    This is a more advanced distribution that considers:
    - Continent completion opportunities
    - Border territories (adjacent to enemy territories)
    - Current army counts
    
    Args:
        player_id: ID of the player receiving armies
        total_armies: Total number of armies to distribute
        game_state: Current game state
    
    Returns:
        Dict mapping territory_id -> armies_added
    """
    owned_territories = game_state.map.get_territories_by_owner(player_id)
    
    if not owned_territories:
        return {}
    
    # Calculate strategic weights for each territory
    territory_weights = {}
    
    for territory in owned_territories:
        weight = 1.0  # Base weight
        
        # Check if territory is on a border (adjacent to enemy territory)
        is_border = False
        for connected_id in game_state.map.get_connected_territories(territory.id):
            connected_territory = game_state.map.get_territory(connected_id)
            if connected_territory and connected_territory.owner != player_id:
                is_border = True
                break
        
        if is_border:
            weight += 2.0  # Prioritize border territories
        
        # Check continent completion opportunities
        continent = game_state.map.get_continent_for_territory(territory.id)
        if continent:
            control_percentage = game_state.map.get_continent_control_percentage(continent.id, player_id)
            if control_percentage > 0.5:  # More than half controlled
                weight += continent.strategic_value * 1.5
        
        # Consider current army count (fewer armies = higher priority)
        current_armies = territory.armies
        if current_armies < 3:
            weight += 1.0
        
        territory_weights[territory.id] = weight
    
    # Normalize weights
    total_weight = sum(territory_weights.values())
    if total_weight == 0:
        return distribute_armies_randomly(player_id, total_armies, game_state)
    
    # Distribute armies based on weights
    armies_per_territory = {}
    remaining_armies = total_armies
    territory_ids = list(territory_weights.keys())
    
    # First pass: give minimum armies to each territory
    for territory_id in territory_ids:
        armies_per_territory[territory_id] = 0
    
    # Distribute remaining armies based on weights
    for _ in range(remaining_armies):
        # Weighted random selection
        territory_id = random.choices(
            territory_ids, 
            weights=[territory_weights[tid] for tid in territory_ids]
        )[0]
        armies_per_territory[territory_id] += 1
    
    return armies_per_territory


def apply_army_distribution(player_id: str, armies_per_territory: Dict[str, int], game_state: 'GameState') -> None:
    """
    Apply army distribution to the game state.
    
    Args:
        player_id: ID of the player receiving armies
        armies_per_territory: Dict mapping territory_id -> armies_added
        game_state: Current game state
    """
    for territory_id, armies_added in armies_per_territory.items():
        territory = game_state.map.get_territory(territory_id)
        if territory and territory.owner == player_id:
            new_army_count = territory.armies + armies_added
            game_state.map.set_territory_armies(territory_id, new_army_count)
