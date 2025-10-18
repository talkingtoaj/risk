"""
Game State Converter - Converts existing game state to AI interface format
"""
from typing import Dict, Tuple
from .ai_interface import GameState, Territory, Player, Action, Continent
from .game_state import GameState as OldGameState, GamePhase


class GameStateConverter:
    """Converts old game state to new AI interface format"""
    
    def convert_to_ai_state(self, old_game_state: OldGameState) -> GameState:
        """Convert old game state to new AI interface format"""
        
        # Convert territories
        territories = {}
        for territory_id, old_territory in old_game_state.map.territories.items():
            # Get continent for this territory
            continent = old_game_state.map.get_continent_for_territory(territory_id)
            continent_id = continent.id if continent else None
            
            territories[territory_id] = Territory(
                id=territory_id,
                name=old_territory.name,
                owner_id=old_territory.owner or "none",
                armies=old_territory.armies,
                position=(old_territory.x, old_territory.y),
                connected_territories=tuple(old_game_state.map.get_connected_territories(territory_id)),
                continent_id=continent_id
            )
        
        # Convert players
        players = {}
        for player in old_game_state.player_manager.get_all_players():
            territories_owned = [t.id for t in old_game_state.map.get_territories_by_owner(player.id)]
            players[player.id] = Player(
                id=player.id,
                name=player.name,
                player_type=player.player_type.value,
                color=player.color,
                territories_owned=tuple(territories_owned),
                total_armies=sum(t.armies for t in old_game_state.map.get_territories_by_owner(player.id))
            )
        
        # Convert continents
        continents = {}
        continent_ownership = {}
        continent_control_percentage = {}
        
        for continent_id, old_continent in old_game_state.map.continents.items():
            continents[continent_id] = Continent(
                id=continent_id,
                name=old_continent.name,
                territory_ids=tuple(old_continent.territory_ids),
                bonus_armies=old_continent.bonus_armies,
                color=old_continent.color,
                strategic_value=old_continent.strategic_value
            )
            
            # Calculate continent ownership and control percentages
            for player in old_game_state.player_manager.get_all_players():
                if continent_id not in continent_control_percentage:
                    continent_control_percentage[continent_id] = {}
                
                control_pct = old_game_state.map.get_continent_control_percentage(continent_id, player.id)
                continent_control_percentage[continent_id][player.id] = control_pct
                
                # Set owner if fully controlled
                if control_pct == 1.0:
                    continent_ownership[continent_id] = player.id
        
        # Convert phase
        phase = "attack" if old_game_state.phase == GamePhase.PLAYING else old_game_state.phase.value
        
        # Get unmoved armies (for reinforce phase)
        unmoved_armies = getattr(old_game_state, 'unmoved_armies', {})
        
        # Create AI game state
        ai_game_state = GameState(
            game_id="current_game",
            turn_number=old_game_state.turn_count,
            current_player_id=old_game_state.get_current_player().id if old_game_state.get_current_player() else "none",
            phase=phase,
            winner=old_game_state.winner.id if old_game_state.winner else None,
            territories=territories,
            players=players,
            continents=continents,
            continent_ownership=continent_ownership,
            continent_control_percentage=continent_control_percentage,
            unmoved_armies=unmoved_armies,
            available_actions=()  # Will be populated by action generator
        )
        
        return ai_game_state
