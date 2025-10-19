"""
Random AI Agent - Makes random moves with 70% chance of additional actions
"""
import random
from typing import List
from .ai_interface import AIAgent, GameState, Action, AttackAction, ReinforceAction, EndTurnAction, ActionResult


class RandomAI:
    """Random AI that makes random moves with chance of additional actions"""
    agent_id: str = "random_ai"
    agent_name: str = "Random AI"
    personality_type: str = "random"
    
    def __init__(self, additional_action_chance: float = 0.7):
        self.additional_action_chance = additional_action_chance
    
    def get_move(self, game_state: GameState) -> Action:
        """Make a random valid move"""
        if not game_state.available_actions:
            return EndTurnAction()
        
        # Filter out EndTurnAction for the first move
        non_end_actions = [a for a in game_state.available_actions if not isinstance(a, EndTurnAction)]
        
        if not non_end_actions:
            return EndTurnAction()
        
        return random.choice(non_end_actions)
    
    def should_take_additional_action(self, game_state: GameState) -> bool:
        """Determine if AI should take an additional action"""
        # Check if there are any non-end actions available
        non_end_actions = [a for a in game_state.available_actions if not isinstance(a, EndTurnAction)]
        
        if not non_end_actions:
            return False
        
        # 70% chance of taking additional action
        return random.random() < self.additional_action_chance
    
    def on_action_result(self, result: ActionResult) -> None:
        """Called after an action is executed"""
        if result.success:
            print(f"🤖 AI action successful: {result.message}")
        else:
            print(f"🤖 AI action failed: {result.message}")
