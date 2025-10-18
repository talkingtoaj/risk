# AI Agent Interface Design Document

## Overview

Simple, elegant interface for AI agents in the Battle game. Provides complete game state information through clean data structures and action-based interactions.

## Core Principles

1. **Complete Information**: AI gets everything needed to make decisions
2. **Simple Actions**: Clear, validated action interface
3. **Immutable State**: Safe, predictable game state snapshots
4. **Pythonic Design**: Uses modern Python patterns and type hints

## Data Structures

### Core Game State

```python
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Union, Protocol
from enum import Enum

@dataclass(frozen=True)
class Territory:
    """Immutable territory information"""
    id: str
    name: str
    owner_id: str
    armies: int
    position: Tuple[int, int]
    connected_territories: Tuple[str, ...]
    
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
    unmoved_armies: Dict[str, int]  # Only relevant in reinforce phase
    
    # Available actions
    available_actions: Tuple['Action', ...]
    
    def get_player_territories(self, player_id: str) -> Tuple[Territory, ...]:
        """Get territories owned by a player"""
        return tuple(t for t in self.territories.values() if t.owner_id == player_id)
    
    def get_attackable_territories(self, player_id: str) -> Tuple[Territory, ...]:
        """Get territories that can attack"""
        return tuple(t for t in self.get_player_territories(player_id) if t.can_attack)
```

### Action System

```python
# Simple action types using union types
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
```

## AI Agent Interface

### Simple AI Protocol

```python
class AIAgent(Protocol):
    """Protocol for AI agents - simple and pythonic"""
    agent_id: str
    agent_name: str
    
    def get_move(self, game_state: GameState) -> Action:
        """Get the next move for this AI agent"""
        ...
    
    def on_action_result(self, result: ActionResult) -> None:
        """Called after an action is executed (optional)"""
        ...
```

### Action Generation

```python
class ActionGenerator:
    """Generates all valid actions for a player"""
    
    def generate_actions(self, game_state: GameState, player_id: str) -> Tuple[Action, ...]:
        """Generate all valid actions for a player"""
        actions = []
        
        if game_state.phase == "attack":
            actions.extend(self._generate_attack_actions(game_state, player_id))
        elif game_state.phase == "reinforce":
            actions.extend(self._generate_reinforce_actions(game_state, player_id))
        
        actions.append(EndTurnAction())
        return tuple(actions)
    
    def _generate_attack_actions(self, game_state: GameState, player_id: str) -> List[AttackAction]:
        """Generate all possible attack actions"""
        return [
            AttackAction(from_territory=territory.id, to_territory=connected_id, armies=armies)
            for territory in game_state.get_attackable_territories(player_id)
            for connected_id in territory.connected_territories
            if game_state.territories[connected_id].owner_id != player_id
            for armies in range(1, min(territory.armies - 1, 3) + 1)
        ]
    
    def _generate_reinforce_actions(self, game_state: GameState, player_id: str) -> List[ReinforceAction]:
        """Generate all possible reinforce actions"""
        return [
            ReinforceAction(from_territory=from_id, to_territory=to_id, armies=armies)
            for from_id, unmoved_count in game_state.unmoved_armies.items()
            if unmoved_count > 0
            for to_id in game_state.territories[from_id].connected_territories
            if game_state.territories[to_id].owner_id == player_id
            for armies in range(1, unmoved_count + 1)
        ]
```

## Strategic Information (Optional)

### Simple Territory Value Calculator

```python
class TerritoryCalculator:
    """Simple strategic value calculator"""
    
    def calculate_values(self, game_state: GameState) -> Dict[str, float]:
        """Calculate strategic value for all territories"""
        return {
            territory_id: self._calculate_value(territory, game_state)
            for territory_id, territory in game_state.territories.items()
        }
    
    def _calculate_value(self, territory: Territory, game_state: GameState) -> float:
        """Calculate value for a single territory"""
        value = 1.0  # Base value
        
        # Connection value
        value += len(territory.connected_territories) * 0.1
        
        # Army value
        value += territory.armies * 0.05
        
        # Border territory bonus
        enemy_neighbors = sum(
            1 for tid in territory.connected_territories
            if game_state.territories[tid].owner_id != territory.owner_id
        )
        value += enemy_neighbors * 0.2
        
        return value
```

## Example Usage

### Simple JSON Format

```json
{
  "game_id": "game_123",
  "turn_number": 5,
  "current_player_id": "player_1",
  "phase": "attack",
  "winner": null,
  
  "territories": {
    "A": {
      "id": "A",
      "name": "North",
      "owner_id": "player_1",
      "armies": 5,
      "position": [300, 100],
      "connected_territories": ["B", "F"]
    }
  },
  
  "players": {
    "player_1": {
      "id": "player_1",
      "name": "Player 1",
      "player_type": "human",
      "color": [255, 0, 0],
      "territories_owned": ["A", "B", "C"],
      "total_armies": 12
    }
  },
  
  "unmoved_armies": {
    "A": 5,
    "B": 3,
    "C": 4
  },
  
  "available_actions": [
    {
      "type": "AttackAction",
      "from_territory": "A",
      "to_territory": "F",
      "armies": 1
    }
  ]
}
```

## AI Agent Examples

### Random AI

```python
import random

class RandomAI:
    """Simple random AI agent"""
    agent_id: str = "random_ai"
    agent_name: str = "Random AI"
    
    def get_move(self, game_state: GameState) -> Action:
        """Make a random valid move"""
        if not game_state.available_actions:
            return EndTurnAction()
        return random.choice(game_state.available_actions)
    
    def on_action_result(self, result: ActionResult) -> None:
        pass
```

### Strategic AI

```python
class StrategicAI:
    """Strategic AI that makes calculated decisions"""
    agent_id: str = "strategic_ai"
    agent_name: str = "Strategic AI"
    
    def __init__(self):
        self.calculator = TerritoryCalculator()
    
    def get_move(self, game_state: GameState) -> Action:
        """Make a strategic move"""
        attack_actions = [a for a in game_state.available_actions if isinstance(a, AttackAction)]
        reinforce_actions = [a for a in game_state.available_actions if isinstance(a, ReinforceAction)]
        
        if attack_actions:
            return self._choose_best_attack(attack_actions, game_state)
        elif reinforce_actions:
            return self._choose_best_reinforcement(reinforce_actions, game_state)
        else:
            return EndTurnAction()
    
    def _choose_best_attack(self, actions: List[AttackAction], game_state: GameState) -> AttackAction:
        """Choose the best attack based on territory value"""
        territory_values = self.calculator.calculate_values(game_state)
        
        best_action = None
        best_score = -1
        
        for action in actions:
            target_value = territory_values[action.to_territory]
            # Simple scoring: prefer attacking high-value territories
            score = target_value
            
            if score > best_score:
                best_score = score
                best_action = action
        
        return best_action or actions[0]
    
    def on_action_result(self, result: ActionResult) -> None:
        pass
```

## Integration

### Game Engine Integration

```python
class GameEngine:
    """Simple game engine for AI integration"""
    
    def __init__(self):
        self.ai_agents: Dict[str, AIAgent] = {}
        self.action_generator = ActionGenerator()
    
    def register_ai(self, agent: AIAgent) -> None:
        """Register an AI agent"""
        self.ai_agents[agent.agent_id] = agent
    
    def get_ai_move(self, player_id: str, game_state: GameState) -> Action:
        """Get a move from an AI agent"""
        if player_id not in self.ai_agents:
            raise ValueError(f"No AI agent registered for player {player_id}")
        
        # Generate available actions
        game_state.available_actions = self.action_generator.generate_actions(game_state, player_id)
        
        # Get move from AI agent
        agent = self.ai_agents[player_id]
        return agent.get_move(game_state)
```

## Benefits

1. **Simple**: Clean, minimal interface
2. **Immutable**: Safe game state snapshots
3. **Pythonic**: Uses modern Python patterns
4. **Extensible**: Easy to add new AI strategies
5. **Type Safe**: Full type hints throughout
6. **Efficient**: Generator expressions for action creation
