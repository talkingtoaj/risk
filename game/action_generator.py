"""
Action Generation System - Generates all valid actions for AI agents
"""
from typing import List, Tuple
from .ai_interface import GameState, Action, AttackAction, ReinforceAction, EndTurnAction


class ActionGenerator:
    """Generates all valid actions for a player"""
    
    def generate_actions(self, game_state: GameState, player_id: str) -> Tuple[Action, ...]:
        """Generate all valid actions for a player"""
        actions = []
        
        # Always generate attack actions
        actions.extend(self._generate_attack_actions(game_state, player_id))
        
        # Also generate reinforce actions (simplified - no unmoved armies tracking for now)
        actions.extend(self._generate_simple_reinforce_actions(game_state, player_id))
        
        actions.append(EndTurnAction())
        return tuple(actions)
    
    def _generate_simple_reinforce_actions(self, game_state: GameState, player_id: str) -> List[ReinforceAction]:
        """Generate simple reinforce actions (move armies between own territories)"""
        actions = []
        
        for territory_id, territory in game_state.territories.items():
            if territory.owner_id == player_id and territory.armies > 1:
                # Can move armies from this territory
                for connected_id in territory.connected_territories:
                    connected_territory = game_state.territories[connected_id]
                    if connected_territory.owner_id == player_id:
                        # Move maximum armies (simplified)
                        max_armies = territory.armies - 1
                        if max_armies > 0:
                            actions.append(ReinforceAction(
                                from_territory=territory_id,
                                to_territory=connected_id,
                                armies=max_armies
                            ))
        
        return actions
    
    def _generate_attack_actions(self, game_state: GameState, player_id: str) -> List[AttackAction]:
        """Generate all possible attack actions (always use max armies)"""
        return [
            AttackAction(from_territory=territory.id, to_territory=connected_id, armies=min(territory.armies - 1, 3))
            for territory in game_state.get_attackable_territories(player_id)
            for connected_id in territory.connected_territories
            if game_state.territories[connected_id].owner_id != player_id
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
