"""
Army calculation logic for the battle game.
"""
from typing import Dict, TYPE_CHECKING

if TYPE_CHECKING:
    from .game_state import GameState


def calculate_base_armies(territories_owned: int) -> int:
    """
    Calculate base armies based on territories owned.
    
    Formula: max(3, territories_owned // 3)
    This ensures players get at least 3 armies per turn.
    """
    return max(3, territories_owned // 3)


def calculate_continent_bonus(player_id: str, game_state: 'GameState') -> int:
    """
    Calculate continent bonus armies for a player.
    
    Sums up bonus armies from all fully controlled continents.
    """
    total_bonus = 0
    controlled_continents = game_state.map.get_continents_by_owner(player_id)
    
    for continent in controlled_continents:
        total_bonus += continent.bonus_armies
    
    return total_bonus


def calculate_total_armies(player_id: str, game_state: 'GameState') -> int:
    """
    Calculate total armies a player receives at the start of their turn.
    
    Returns: base armies + continent bonuses
    """
    owned_territories = game_state.map.get_territories_by_owner(player_id)
    base_armies = calculate_base_armies(len(owned_territories))
    continent_bonus = calculate_continent_bonus(player_id, game_state)
    
    return base_armies + continent_bonus


def get_army_breakdown(player_id: str, game_state: 'GameState') -> Dict[str, int]:
    """
    Get detailed breakdown of army calculation for a player.
    
    Returns:
        {
            'base_armies': int,
            'continent_bonus': int,
            'total_armies': int,
            'controlled_continents': List[str],
            'territories_owned': int
        }
    """
    owned_territories = game_state.map.get_territories_by_owner(player_id)
    controlled_continents = game_state.map.get_continents_by_owner(player_id)
    
    base_armies = calculate_base_armies(len(owned_territories))
    continent_bonus = calculate_continent_bonus(player_id, game_state)
    total_armies = base_armies + continent_bonus
    
    return {
        'base_armies': base_armies,
        'continent_bonus': continent_bonus,
        'total_armies': total_armies,
        'controlled_continents': [c.name for c in controlled_continents],
        'territories_owned': len(owned_territories)
    }
