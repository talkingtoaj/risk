"""
Action Executor - Executes AI actions on the game state
"""
from typing import Dict, Tuple
from .ai_interface import Action, AttackAction, ReinforceAction, EndTurnAction, ActionResult, BattleResult
from .game_state import GameState as OldGameState


class ActionExecutor:
    """Executes AI actions on the game state"""
    
    def execute_action(self, action: Action, old_game_state: OldGameState, player_id: str) -> ActionResult:
        """Execute an AI action on the game state"""
        
        if isinstance(action, AttackAction):
            return self._execute_attack(action, old_game_state, player_id)
        elif isinstance(action, ReinforceAction):
            return self._execute_reinforce(action, old_game_state, player_id)
        elif isinstance(action, EndTurnAction):
            return self._execute_end_turn(action, old_game_state, player_id)
        else:
            return ActionResult(success=False, message=f"Unknown action type: {type(action)}")
    
    def _execute_attack(self, action: AttackAction, old_game_state: OldGameState, player_id: str) -> ActionResult:
        """Execute an attack action"""
        result = old_game_state.attack(
            action.from_territory,
            action.to_territory,
            action.armies,
            player_id
        )
        
        if result["success"]:
            # Convert battle result to AI format
            battle_result = BattleResult(
                attacker_rolls=tuple(result["attacker_rolls"]),
                defender_rolls=tuple(result["defender_rolls"]),
                attacker_losses=result["attacker_losses"],
                defender_losses=result["defender_losses"],
                conquered=result["conquered"],
                armies_moved=result.get("armies_moved")
            )
            
            message = f"Attacked {action.to_territory} from {action.from_territory} with {action.armies} armies"
            if result["conquered"]:
                message += " - TERRITORY CONQUERED!"
            
            return ActionResult(
                success=True,
                message=message,
                battle_result=battle_result
            )
        else:
            return ActionResult(
                success=False,
                message=result["message"]
            )
    
    def _execute_reinforce(self, action: ReinforceAction, old_game_state: OldGameState, player_id: str) -> ActionResult:
        """Execute a reinforce action"""
        from_territory = old_game_state.map.get_territory(action.from_territory)
        to_territory = old_game_state.map.get_territory(action.to_territory)
        
        if not from_territory or not to_territory:
            return ActionResult(success=False, message="Territory not found")
        
        # Validate the reinforce move
        if from_territory.owner != player_id or to_territory.owner != player_id:
            return ActionResult(success=False, message="Both territories must be owned by the same player")
        
        if not old_game_state.map.are_connected(action.from_territory, action.to_territory):
            return ActionResult(success=False, message="Territories must be connected")
        
        if action.armies <= 0 or action.armies >= from_territory.armies:
            return ActionResult(success=False, message="Invalid army count")
        
        # Execute the move
        from_territory.armies -= action.armies
        to_territory.armies += action.armies
        
        message = f"Moved {action.armies} armies from {from_territory.name} to {to_territory.name}"
        
        return ActionResult(
            success=True,
            message=message
        )
    
    def _execute_end_turn(self, action: EndTurnAction, old_game_state: OldGameState, player_id: str) -> ActionResult:
        """Execute an end turn action"""
        # Move to next player
        next_player = old_game_state.next_turn()
        
        return ActionResult(
            success=True,
            message=f"Turn ended. Next player: {next_player.name}"
        )
