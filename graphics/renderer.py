"""
Pygame rendering system for the battle game.
"""
import pygame
from typing import Dict, List, Tuple, Optional
from game.map import Map, Territory
from game.player import Player


class Renderer:
    """Handles all pygame rendering for the game."""
    
    def __init__(self, width: int = 800, height: int = 600):
        pygame.init()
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
    
    def render_game(self, game_map: Map, current_player: Optional[Player], game_status: Dict) -> None:
        """Render the entire game state."""
        self.screen.fill(self.colors['background'])
        
        # Render connections first (so they appear behind territories)
        self._render_connections(game_map)
        
        # Render territories
        self._render_territories(game_map)
        
        # Render UI
        self._render_ui(current_player, game_status)
        
        pygame.display.flip()
    
    def _render_connections(self, game_map: Map) -> None:
        """Render connections between territories."""
        for territory in game_map.get_all_territories():
            connected_territories = game_map.get_connected_territories(territory.id)
            
            for connected_id in connected_territories:
                connected_territory = game_map.get_territory(connected_id)
                if connected_territory:
                    # Draw line between territories
                    start_pos = (territory.x, territory.y)
                    end_pos = (connected_territory.x, connected_territory.y)
                    pygame.draw.line(self.screen, self.colors['connection'], start_pos, end_pos, 2)
    
    def _render_territories(self, game_map: Map) -> None:
        """Render all territories on the map."""
        for territory in game_map.get_all_territories():
            self._render_territory(territory)
    
    def _render_territory(self, territory: Territory) -> None:
        """Render a single territory."""
        # Determine territory color based on owner
        if territory.owner:
            # Get player color (simplified - would need player manager in real implementation)
            if territory.owner == "player1":
                color = (255, 100, 100)  # Red
            elif territory.owner == "ai1":
                color = (100, 100, 255)  # Blue
            else:
                color = self.colors['territory_default']
        else:
            color = self.colors['territory_default']
        
        # Draw territory circle
        pygame.draw.circle(self.screen, color, (territory.x, territory.y), self.territory_radius)
        pygame.draw.circle(self.screen, self.colors['territory_border'], (territory.x, territory.y), self.territory_radius, 3)
        
        # Draw territory name
        name_text = self.font_small.render(territory.name, True, self.colors['text'])
        name_rect = name_text.get_rect(center=(territory.x, territory.y - 40))
        self.screen.blit(name_text, name_rect)
        
        # Draw army count
        army_text = self.font_medium.render(str(territory.armies), True, self.colors['text'])
        army_rect = army_text.get_rect(center=(territory.x, territory.y))
        self.screen.blit(army_text, army_rect)
    
    def _render_ui(self, current_player: Optional[Player], game_status: Dict) -> None:
        """Render the game UI."""
        # Current player info
        if current_player:
            player_text = f"Current Player: {current_player.name}"
            player_surface = self.font_medium.render(player_text, True, self.colors['text'])
            self.screen.blit(player_surface, (10, 10))
        
        # Turn count
        turn_text = f"Turn: {game_status.get('turn_count', 0)}"
        turn_surface = self.font_medium.render(turn_text, True, self.colors['text'])
        self.screen.blit(turn_surface, (10, 40))
        
        # Game phase
        phase_text = f"Phase: {game_status.get('phase', 'unknown')}"
        phase_surface = self.font_medium.render(phase_text, True, self.colors['text'])
        self.screen.blit(phase_surface, (10, 70))
        
        # Winner announcement
        if game_status.get('winner'):
            winner_text = f"Winner: {game_status['winner']}!"
            winner_surface = self.font_large.render(winner_text, True, (255, 255, 0))
            winner_rect = winner_surface.get_rect(center=(self.width // 2, 50))
            self.screen.blit(winner_surface, winner_rect)
    
    def get_territory_at_position(self, pos: Tuple[int, int], game_map: Map) -> Optional[Territory]:
        """Get territory at the given screen position."""
        x, y = pos
        
        for territory in game_map.get_all_territories():
            # Calculate distance from click to territory center
            distance = ((x - territory.x) ** 2 + (y - territory.y) ** 2) ** 0.5
            if distance <= self.territory_radius:
                return territory
        
        return None
    
    def cleanup(self) -> None:
        """Clean up pygame resources."""
        pygame.quit()
