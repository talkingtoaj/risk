"""
AI Strategy for continent control and strategic decision making.
"""
from typing import List, Tuple, Optional, TYPE_CHECKING
import random

from .ai_interface import Continent, Territory

if TYPE_CHECKING:
    from .ai_interface import GameState


def calculate_continent_value(continent: Continent, player_id: str, game_state: 'GameState') -> float:
    """
    Calculate the strategic value of a continent for a player.
    
    Considers:
    - Bonus armies from controlling the continent
    - Strategic position and completion percentage
    - Current control percentage
    
    Returns a value between 0.0 and 1.0
    """
    if not continent:
        return 0.0
    
    # Base value from bonus armies (normalized)
    bonus_value = min(continent.bonus_armies / 5.0, 1.0)  # Cap at 5 armies for normalization
    
    # Strategic value from the continent definition
    strategic_value = continent.strategic_value
    
    # Control percentage bonus
    control_percentage = game_state.get_continent_control_percentage(continent.id, player_id)
    control_bonus = control_percentage * 0.5  # Up to 0.5 bonus for full control
    
    # Completion opportunity bonus
    completion_bonus = 0.0
    if control_percentage > 0.5:  # More than half controlled
        completion_bonus = (control_percentage - 0.5) * 0.3  # Up to 0.3 bonus for near completion
    
    total_value = (bonus_value * 0.4 + strategic_value * 0.3 + control_bonus + completion_bonus)
    return min(total_value, 1.0)


def get_continent_attack_targets(player_id: str, game_state: 'GameState') -> List[Tuple[str, str, float]]:
    """
    Get territories to attack for continent control.
    
    Returns:
        List of tuples: (continent_id, territory_id, strategic_value)
        Sorted by strategic value (highest first)
    """
    targets = []
    player_territories = game_state.get_player_territories(player_id)
    
    for territory in player_territories:
        if not territory.can_attack:
            continue
        
        # Get connected enemy territories
        for connected_id in territory.connected_territories:
            connected_territory = game_state.territories.get(connected_id)
            if not connected_territory or connected_territory.owner_id == player_id:
                continue
            
            # Get the continent of the target territory
            target_continent = game_state.get_continent_for_territory(connected_id)
            if not target_continent:
                continue
            
            # Calculate strategic value
            strategic_value = calculate_continent_value(target_continent, player_id, game_state)
            
            # Add bonus for territories in continents we partially control
            control_percentage = game_state.get_continent_control_percentage(target_continent.id, player_id)
            if control_percentage > 0:
                strategic_value += control_percentage * 0.2
            
            targets.append((target_continent.id, connected_id, strategic_value))
    
    # Sort by strategic value (highest first)
    targets.sort(key=lambda x: x[2], reverse=True)
    return targets


def should_prioritize_continent(continent_id: str, player_id: str, game_state: 'GameState') -> bool:
    """
    Determine if a continent is worth prioritizing for attack.
    
    Returns True if:
    - Player controls more than 50% of the continent
    - Continent has high strategic value
    - Player is close to completing the continent
    """
    continent = game_state.continents.get(continent_id)
    if not continent:
        return False
    
    control_percentage = game_state.get_continent_control_percentage(continent_id, player_id)
    continent_value = calculate_continent_value(continent, player_id, game_state)
    
    # Prioritize if we control more than 50% and it's valuable
    if control_percentage > 0.5 and continent_value > 0.6:
        return True
    
    # Prioritize if we're very close to completion (80%+)
    if control_percentage > 0.8:
        return True
    
    # Prioritize if it's a high-value continent and we have some control
    if continent_value > 0.7 and control_percentage > 0.3:
        return True
    
    return False


def get_best_continent_target(player_id: str, game_state: 'GameState') -> Optional[str]:
    """
    Get the best continent to focus on for the current player.
    
    Returns the continent_id of the most strategic target, or None if no good targets.
    """
    targets = get_continent_attack_targets(player_id, game_state)
    
    if not targets:
        return None
    
    # Group targets by continent
    continent_targets = {}
    for continent_id, territory_id, value in targets:
        if continent_id not in continent_targets:
            continent_targets[continent_id] = []
        continent_targets[continent_id].append((territory_id, value))
    
    # Find the continent with the highest average strategic value
    best_continent = None
    best_value = 0.0
    
    for continent_id, territory_targets in continent_targets.items():
        avg_value = sum(value for _, value in territory_targets) / len(territory_targets)
        
        # Bonus for continents we should prioritize
        if should_prioritize_continent(continent_id, player_id, game_state):
            avg_value += 0.2
        
        if avg_value > best_value:
            best_value = avg_value
            best_continent = continent_id
    
    return best_continent


def get_continent_defense_priority(player_id: str, game_state: 'GameState') -> List[Tuple[str, float]]:
    """
    Get territories that should be prioritized for defense based on continent control.
    
    Returns:
        List of tuples: (territory_id, defense_priority)
        Sorted by priority (highest first)
    """
    defense_priorities = []
    player_territories = game_state.get_player_territories(player_id)
    
    for territory in player_territories:
        priority = 1.0  # Base priority
        
        # Check if territory is on a border
        is_border = False
        for connected_id in territory.connected_territories:
            connected_territory = game_state.territories.get(connected_id)
            if connected_territory and connected_territory.owner_id != player_id:
                is_border = True
                break
        
        if is_border:
            priority += 1.0
        
        # Check continent importance
        continent = game_state.get_continent_for_territory(territory.id)
        if continent:
            continent_value = calculate_continent_value(continent, player_id, game_state)
            priority += continent_value * 0.5
            
            # Extra priority for territories in continents we control
            if game_state.is_continent_fully_controlled(continent.id, player_id):
                priority += 0.5
        
        # Lower priority for territories with many armies (already well defended)
        if territory.armies > 5:
            priority -= 0.3
        
        defense_priorities.append((territory.id, priority))
    
    # Sort by priority (highest first)
    defense_priorities.sort(key=lambda x: x[1], reverse=True)
    return defense_priorities
