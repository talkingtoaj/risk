"""
AI Integration System - Integrates new AI interface with existing game
"""
from typing import Dict, Optional
from .ai_interface import AIAgent, GameState, Action
from .action_generator import ActionGenerator
from .game_state_converter import GameStateConverter
from .action_executor import ActionExecutor
from .random_ai import RandomAI
from .strategic_ai import StrategicAI


class AIIntegration:
    """Integrates new AI interface with existing game system"""
    
    def __init__(self):
        self.ai_agents: Dict[str, AIAgent] = {}
        self.action_generator = ActionGenerator()
        self.state_converter = GameStateConverter()
        self.action_executor = ActionExecutor()
    
    def register_ai_agent(self, agent: AIAgent) -> None:
        """Register an AI agent"""
        self.ai_agents[agent.agent_id] = agent
        print(f"🤖 Registered AI agent: {agent.agent_name}")
    
    def get_ai_move(self, player_id: str, old_game_state) -> Optional[Action]:
        """Get a move from an AI agent"""
        if player_id not in self.ai_agents:
            return None
        
        # Convert game state to AI format
        ai_game_state = self.state_converter.convert_to_ai_state(old_game_state)
        
        # Generate available actions and create new game state with actions
        available_actions = self.action_generator.generate_actions(ai_game_state, player_id)
        
        # Create new game state with available actions (since it's frozen)
        from .ai_interface import GameState
        ai_game_state_with_actions = GameState(
            game_id=ai_game_state.game_id,
            turn_number=ai_game_state.turn_number,
            current_player_id=ai_game_state.current_player_id,
            phase=ai_game_state.phase,
            winner=ai_game_state.winner,
            territories=ai_game_state.territories,
            players=ai_game_state.players,
            continents=ai_game_state.continents,
            continent_ownership=ai_game_state.continent_ownership,
            continent_control_percentage=ai_game_state.continent_control_percentage,
            unmoved_armies=ai_game_state.unmoved_armies,
            available_actions=tuple(available_actions)
        )
        
        # Get move from AI agent
        agent = self.ai_agents[player_id]
        return agent.get_move(ai_game_state_with_actions)
    
    def execute_ai_action(self, action: Action, old_game_state, player_id: str) -> bool:
        """Execute an AI action and return success status"""
        result = self.action_executor.execute_action(action, old_game_state, player_id)
        
        # Notify AI agent of result
        if player_id in self.ai_agents:
            self.ai_agents[player_id].on_action_result(result)
        
        return result.success
    
    def should_ai_take_additional_action(self, player_id: str, old_game_state) -> bool:
        """Check if AI should take an additional action"""
        if player_id not in self.ai_agents:
            return False
        
        agent = self.ai_agents[player_id]
        
        # Check if agent has the method (for RandomAI)
        if hasattr(agent, 'should_take_additional_action'):
            ai_game_state = self.state_converter.convert_to_ai_state(old_game_state)
            available_actions = self.action_generator.generate_actions(ai_game_state, player_id)
            
            # Create new game state with available actions (since it's frozen)
            from .ai_interface import GameState
            ai_game_state_with_actions = GameState(
                game_id=ai_game_state.game_id,
                turn_number=ai_game_state.turn_number,
                current_player_id=ai_game_state.current_player_id,
                phase=ai_game_state.phase,
                winner=ai_game_state.winner,
                territories=ai_game_state.territories,
                players=ai_game_state.players,
                continents=ai_game_state.continents,
                continent_ownership=ai_game_state.continent_ownership,
                continent_control_percentage=ai_game_state.continent_control_percentage,
                unmoved_armies=ai_game_state.unmoved_armies,
                available_actions=tuple(available_actions)
            )
            
            return agent.should_take_additional_action(ai_game_state_with_actions)
        
        return False
    
    def setup_default_ai(self, num_ai_players: int = 1) -> None:
        """Set up AI players with random assignment of intelligence types"""
        import random
        
        self.ai_agents.clear()
        
        print("🤖 AI Personality Assignment:")
        
        for i in range(num_ai_players):
            ai_id = f"ai{i + 1}"
            
            # Randomly choose AI type (50/50 split)
            if random.random() < 0.5:
                ai_agent = RandomAI(additional_action_chance=0.7)
                ai_agent.agent_id = ai_id
                ai_agent.agent_name = f"Random AI {i + 1}"
                ai_agent.personality_type = "random"
                personality = "🎲 Random (Stupid)"
            else:
                ai_agent = StrategicAI(additional_action_chance=0.95, debug=True)
                ai_agent.agent_id = ai_id
                ai_agent.agent_name = f"Strategic AI {i + 1}"
                ai_agent.personality_type = "strategic"
                personality = "🧠 Strategic (Calculated)"
            
            self.register_ai_agent(ai_agent)
            print(f"  {ai_agent.agent_name}: {personality}")
