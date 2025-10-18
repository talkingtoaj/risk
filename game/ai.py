"""
AI system for the battle game.
"""
import random
from typing import List, Optional, Tuple
from .map import Map, Territory
from .player import Player


class AI:
    """Base AI class for the battle game."""
    
    def __init__(self, player_id: str):
        self.player_id = player_id
    
    def make_move(self, game_map: Map, player: Player) -> Optional[dict]:
        """
        Make a move for the AI player.
        Returns a dictionary with move information or None if no valid move.
        """
        raise NotImplementedError("Subclasses must implement make_move")


class RandomAI(AI):
    """AI that makes random moves."""
    
    def make_move(self, game_map: Map, player: Player) -> Optional[dict]:
        """Make a random move."""
        # Get all territories owned by this player
        owned_territories = game_map.get_territories_by_owner(self.player_id)
        
        if not owned_territories:
            return None
        
        # Filter territories that have armies > 1 (can attack)
        attackable_territories = [t for t in owned_territories if t.armies > 1]
        
        if not attackable_territories:
            return None
        
        # Choose a random territory to attack from
        from_territory = random.choice(attackable_territories)
        
        # Get connected territories that are not owned by this player
        connected_territories = game_map.get_connected_territories(from_territory.id)
        enemy_territories = []
        
        for territory_id in connected_territories:
            territory = game_map.get_territory(territory_id)
            if territory and territory.owner != self.player_id:
                enemy_territories.append(territory)
        
        if not enemy_territories:
            return None
        
        # Choose a random enemy territory to attack
        to_territory = random.choice(enemy_territories)
        
        # Determine number of armies to attack with (1 to min(armies-1, 3))
        max_armies = from_territory.armies - 1
        armies_to_attack = random.randint(1, min(max_armies, 3))  # RISK rule: max 3 dice
        
        return {
            "action": "attack",
            "from_territory": from_territory.id,
            "to_territory": to_territory.id,
            "armies": armies_to_attack
        }


class AIManager:
    """Manages AI players in the game."""
    
    def __init__(self):
        self.ai_instances: dict = {}  # player_id -> AI instance
    
    def create_ai(self, player_id: str, ai_type: str = "random") -> AI:
        """Create an AI instance for a player."""
        if ai_type == "random":
            ai = RandomAI(player_id)
        else:
            raise ValueError(f"Unknown AI type: {ai_type}")
        
        self.ai_instances[player_id] = ai
        return ai
    
    def get_ai(self, player_id: str) -> Optional[AI]:
        """Get AI instance for a player."""
        return self.ai_instances.get(player_id)
    
    def make_ai_move(self, player_id: str, game_map: Map, player: Player) -> Optional[dict]:
        """Make a move for an AI player."""
        ai = self.get_ai(player_id)
        if ai:
            return ai.make_move(game_map, player)
        return None
