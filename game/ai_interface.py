"""
AI Interface - Simplified data structures for AI agents
"""
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Union, Protocol
from enum import Enum


@dataclass(frozen=True)
class Continent:
    """Immutable continent information"""
    id: str
    name: str
    territory_ids: Tuple[str, ...]
    bonus_armies: int
    color: Tuple[int, int, int]
    strategic_value: float


@dataclass(frozen=True)
class Territory:
    """Immutable territory information"""
    id: str
    name: str
    owner_id: str
    armies: int
    position: Tuple[int, int]
    connected_territories: Tuple[str, ...]
    continent_id: Optional[str] = None
    
    @property
    def can_attack(self) -> bool:
        return self.armies >= 2


@dataclass(frozen=True)
class Player:
    """Player information"""
    id: str
    name: str
    player_type: str  # "human" or "ai"
    color: Tuple[int, int, int]
    territories_owned: Tuple[str, ...]
    total_armies: int
    personality: Optional[str] = None  # "strategic" or "random" for AI players


@dataclass(frozen=True)
class GameState:
    """Complete, immutable game state snapshot"""
    game_id: str
    turn_number: int
    current_player_id: str
    phase: str  # "attack" or "reinforce"
    winner: Optional[str]
    
    # Core data
    territories: Dict[str, Territory]
    players: Dict[str, Player]
    continents: Dict[str, Continent]
    continent_ownership: Dict[str, str]  # continent_id -> owner_id
    continent_control_percentage: Dict[str, Dict[str, float]]  # continent_id -> player_id -> percentage
    unmoved_armies: Dict[str, int]  # Only relevant in reinforce phase
    
    # Available actions
    available_actions: Tuple['Action', ...]
    
    def get_player_territories(self, player_id: str) -> Tuple[Territory, ...]:
        """Get territories owned by a player"""
        return tuple(t for t in self.territories.values() if t.owner_id == player_id)
    
    def get_attackable_territories(self, player_id: str) -> Tuple[Territory, ...]:
        """Get territories that can attack"""
        return tuple(t for t in self.get_player_territories(player_id) if t.can_attack)
    
    def get_continent_for_territory(self, territory_id: str) -> Optional[Continent]:
        """Get the continent that contains the given territory"""
        territory = self.territories.get(territory_id)
        if territory and territory.continent_id:
            return self.continents.get(territory.continent_id)
        return None
    
    def get_continents_by_owner(self, player_id: str) -> Tuple[Continent, ...]:
        """Get all continents fully controlled by a player"""
        controlled_continents = []
        for continent in self.continents.values():
            if self.is_continent_fully_controlled(continent.id, player_id):
                controlled_continents.append(continent)
        return tuple(controlled_continents)
    
    def is_continent_fully_controlled(self, continent_id: str, player_id: str) -> bool:
        """Check if a player fully controls a continent"""
        continent = self.continents.get(continent_id)
        if not continent:
            return False
        
        for territory_id in continent.territory_ids:
            territory = self.territories.get(territory_id)
            if not territory or territory.owner_id != player_id:
                return False
        
        return True
    
    def get_continent_control_percentage(self, continent_id: str, player_id: str) -> float:
        """Get the percentage of a continent controlled by a player"""
        continent = self.continents.get(continent_id)
        if not continent:
            return 0.0
        
        controlled_count = 0
        for territory_id in continent.territory_ids:
            territory = self.territories.get(territory_id)
            if territory and territory.owner_id == player_id:
                controlled_count += 1
        
        return controlled_count / len(continent.territory_ids)


# Action types using union types
@dataclass(frozen=True)
class AttackAction:
    """Attack another territory"""
    from_territory: str
    to_territory: str
    armies: int


@dataclass(frozen=True)
class ReinforceAction:
    """Move armies between own territories"""
    from_territory: str
    to_territory: str
    armies: int


@dataclass(frozen=True)
class EndTurnAction:
    """End the current turn"""
    pass


# Union type for all actions
Action = Union[AttackAction, ReinforceAction, EndTurnAction]


@dataclass(frozen=True)
class ActionResult:
    """Result of executing an action"""
    success: bool
    message: str
    new_game_state: Optional[GameState] = None
    battle_result: Optional['BattleResult'] = None


@dataclass(frozen=True)
class BattleResult:
    """Result of a battle"""
    attacker_rolls: Tuple[int, ...]
    defender_rolls: Tuple[int, ...]
    attacker_losses: int
    defender_losses: int
    conquered: bool
    armies_moved: Optional[int] = None


class AIAgent(Protocol):
    """Protocol for AI agents - simple and pythonic"""
    agent_id: str
    agent_name: str
    personality_type: str  # "strategic" or "random"
    
    def get_move(self, game_state: GameState) -> Action:
        """Get the next move for this AI agent"""
        ...
    
    def on_action_result(self, result: ActionResult) -> None:
        """Called after an action is executed (optional)"""
        ...
