"""
Pygame rendering system for the battle game.
"""
import pygame
from typing import Dict, List, Tuple, Optional
from game.map import Map, Territory
from game.player import Player, PlayerType
from game.continent import Continent


class Renderer:
    """Handles all pygame rendering for the game."""
    
    def __init__(self, width: int = 1000, height: int = 800):  # Fixed: 1000 wide, 800 tall
        # Initialize only the pygame subsystems we actually use
        pygame.display.init()  # Graphics subsystem
        pygame.font.init()     # Font subsystem
        # Skip pygame.mixer.init() - we don't use audio
        
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Battle Game")
        
        # Colors
        self.colors = {
            'background': (50, 50, 50),
            'territory_default': (200, 200, 200),
            'territory_border': (0, 0, 0),
            'connection': (100, 100, 100),
            'text': (255, 255, 255),
            'ui_background': (80, 80, 80),
            'ui_border': (150, 150, 150)
        }
        
        # Fonts
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 24)
        self.font_small = pygame.font.Font(None, 18)
        
        # Territory circle properties
        self.territory_radius = 30
    
    def render_game(self, game_map: Map, current_player: Optional[Player], game_status: Dict, all_players: Optional[List[Player]] = None, ai_integration = None) -> None:
        """Render the entire game state."""
        self.screen.fill(self.colors['background'])
        
        # Render connections (so they appear behind territories)
        self._render_connections(game_map)
        
        # Render territories
        self._render_territories(game_map, all_players)
        
        # Render UI
        self._render_ui(current_player, game_status, all_players, ai_integration)
        
        # Don't flip here - let main loop handle it after animations
    
    def _render_connections(self, game_map: Map) -> None:
        """Render connections between territories."""
        for territory in game_map.get_all_territories():
            connected_territories = game_map.get_connected_territories(territory.id)
            
            for connected_id in connected_territories:
                connected_territory = game_map.get_territory(connected_id)
                if connected_territory:
                    # Determine connection color based on continent
                    connection_color = self._get_connection_color(territory.id, connected_id, game_map)
                    
                    # Draw line between territories
                    start_pos = (territory.x, territory.y)
                    end_pos = (connected_territory.x, connected_territory.y)
                    pygame.draw.line(self.screen, connection_color, start_pos, end_pos, 2)
    
    def _render_territories(self, game_map: Map, all_players: Optional[List[Player]] = None) -> None:
        """Render all territories on the map."""
        for territory in game_map.get_all_territories():
            self._render_territory(territory, game_map, all_players)
    
    def _render_territory(self, territory: Territory, game_map: Map, all_players: Optional[List[Player]] = None) -> None:
        """Render a single territory."""
        # Determine territory color based on owner
        if territory.owner:
            # Find the player by ID to get their actual color
            player_color = self.colors['territory_default']  # Default to grey
            if all_players:
                for player in all_players:
                    if player.id == territory.owner:
                        player_color = player.color
                        break
        else:
            player_color = self.colors['territory_default']
        
        # Draw territory circle
        pygame.draw.circle(self.screen, player_color, (territory.x, territory.y), self.territory_radius)
        
        # Draw territory border with continent color
        border_color = self._get_territory_border_color(territory.id, game_map)
        pygame.draw.circle(self.screen, border_color, (territory.x, territory.y), self.territory_radius, 3)
        
        # Draw territory name
        name_text = self.font_small.render(territory.name, True, self.colors['text'])
        name_rect = name_text.get_rect(center=(territory.x, territory.y - 40))
        self.screen.blit(name_text, name_rect)
        
        # Draw army count in black
        army_text = self.font_medium.render(str(territory.armies), True, (0, 0, 0))  # Black text
        army_rect = army_text.get_rect(center=(territory.x, territory.y))
        self.screen.blit(army_text, army_rect)
    
    def _render_ui(self, current_player: Optional[Player], game_status: Dict, all_players: Optional[List[Player]] = None, ai_integration = None) -> None:
        """Render the game UI."""
        # Current player info
        if current_player:
            player_text = f"Current Player: {current_player.name}"
            # Use player's color for the text
            player_color = current_player.color if hasattr(current_player, 'color') else self.colors['text']
            player_surface = self.font_medium.render(player_text, True, player_color)
            self.screen.blit(player_surface, (10, 10))
            
            # Other players info
            if all_players and len(all_players) > 1:
                other_players = [p for p in all_players if p.id != current_player.id]
                if other_players:
                    # Render "Other players: " prefix
                    x_offset = 10
                    y_offset = 35
                    
                    prefix_text = "Other players: "
                    prefix_surface = self.font_medium.render(prefix_text, True, self.colors['text'])
                    self.screen.blit(prefix_surface, (x_offset, y_offset))
                    x_offset += prefix_surface.get_width()
                    
                    # Render each player name in their color with personality indicator
                    for i, player in enumerate(other_players):
                        player_color = player.color if hasattr(player, 'color') else self.colors['text']
                        separator = ", " if i > 0 else ""
                        
                        # Determine personality indicator
                        personality_indicator = ""
                        if player.player_type == PlayerType.AI and ai_integration:
                            # Get AI agent for this player
                            ai_agent = ai_integration.ai_agents.get(player.id)
                            if ai_agent:
                                if ai_agent.personality_type == "strategic":
                                    personality_indicator = " (S)"
                                elif ai_agent.personality_type == "random":
                                    personality_indicator = " (-)"
                        
                        name_text = separator + player.name + personality_indicator
                        name_surface = self.font_medium.render(name_text, True, player_color)
                        self.screen.blit(name_surface, (x_offset, y_offset))
                        x_offset += name_surface.get_width()
        
        # Turn count
        turn_text = f"Turn: {game_status.get('turn_count', 0)}"
        turn_surface = self.font_medium.render(turn_text, True, self.colors['text'])
        self.screen.blit(turn_surface, (10, 70))
        
        # Game phase
        phase_text = f"Phase: {game_status.get('phase', 'unknown')}"
        phase_surface = self.font_medium.render(phase_text, True, self.colors['text'])
        self.screen.blit(phase_surface, (10, 100))
        
        # Continent information (if available)
        if 'continents' in game_status:
            self._render_continent_info(game_status['continents'], current_player)
        
        # Winner announcement
        if game_status.get('winner'):
            winner_text = f"Winner: {game_status['winner']}!"
            winner_surface = self.font_large.render(winner_text, True, (255, 255, 0))
            winner_rect = winner_surface.get_rect(center=(self.width // 2, 50))
            self.screen.blit(winner_surface, winner_rect)
    
    def _render_continent_info(self, continent_info: Dict, current_player: Optional[Player]) -> None:
        """Render continent control information."""
        if not current_player:
            return
        
        y_offset = 100
        title_text = "Continent Control:"
        title_surface = self.font_medium.render(title_text, True, self.colors['text'])
        self.screen.blit(title_surface, (10, y_offset))
        y_offset += 30
        
        # Show controlled continents
        controlled_continents = continent_info.get('controlled', [])
        if controlled_continents:
            controlled_text = f"Controlled: {', '.join(controlled_continents)}"
            controlled_surface = self.font_small.render(controlled_text, True, (0, 255, 0))
            self.screen.blit(controlled_surface, (10, y_offset))
            y_offset += 25
        
        # Show continent bonuses
        total_bonus = continent_info.get('total_bonus', 0)
        if total_bonus > 0:
            bonus_text = f"Continent Bonus: +{total_bonus} armies"
            bonus_surface = self.font_small.render(bonus_text, True, (255, 255, 0))
            self.screen.blit(bonus_surface, (10, y_offset))
            y_offset += 25
        
        # Show territories owned
        territories_owned = continent_info.get('territories_owned', 0)
        territories_text = f"Territories: {territories_owned}"
        territories_surface = self.font_small.render(territories_text, True, self.colors['text'])
        self.screen.blit(territories_surface, (10, y_offset))
    
    def _get_connection_color(self, territory1_id: str, territory2_id: str, game_map: Map) -> Tuple[int, int, int]:
        """Get the color for a connection between two territories."""
        continent1 = game_map.get_continent_for_territory(territory1_id)
        continent2 = game_map.get_continent_for_territory(territory2_id)
        
        # If both territories are in the same continent, use continent color
        if continent1 and continent2 and continent1.id == continent2.id:
            return continent1.color
        
        # Otherwise, use default connection color
        return self.colors['connection']
    
    def _get_territory_border_color(self, territory_id: str, game_map: Map) -> Tuple[int, int, int]:
        """Get the border color for a territory based on its continent."""
        continent = game_map.get_continent_for_territory(territory_id)
        
        # If territory is in a continent, use continent color
        if continent:
            return continent.color
        
        # Otherwise, use default border color
        return self.colors['territory_border']
    
    def get_territory_at_position(self, pos: Tuple[int, int], game_map: Map) -> Optional[Territory]:
        """Get territory at the given screen position."""
        x, y = pos
        
        for territory in game_map.get_all_territories():
            # Calculate distance from click to territory center
            distance = ((x - territory.x) ** 2 + (y - territory.y) ** 2) ** 0.5
            if distance <= self.territory_radius:
                return territory
        
        return None
    
    def get_player_color(self, player_id: str, game_map: Map) -> Tuple[int, int, int]:
        """Get the color for a player by their ID."""
        # This is a simplified version - in a real implementation,
        # you'd want to pass the player manager or game state
        if player_id == "player1":
            return (255, 0, 0)  # Red for human player
        elif player_id == "ai1":
            return (0, 0, 255)  # Blue
        elif player_id == "ai2":
            return (0, 255, 0)  # Green
        elif player_id == "ai3":
            return (255, 255, 0)  # Yellow
        elif player_id == "ai4":
            return (255, 0, 255)  # Purple
        else:
            return self.colors['territory_default']
    
    def cleanup(self) -> None:
        """Clean up pygame resources."""
        pygame.quit()
