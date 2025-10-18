"""
Map selector system for choosing different map layouts.
"""
import pygame
from typing import Optional, Dict, List, Tuple
from enum import Enum
from .map import MapType, Map


class MapSelector:
    """Handles map selection UI and logic."""
    
    def __init__(self, width: int = 800, height: int = 780):  # Increased height by 30% (600 * 1.3 = 780)
        self.width = width
        self.height = height
        self.selected_map: Optional[MapType] = None
        self.ai_player_count: int = 1  # Default to 1 AI player
        
        # Map information
        self.map_info = {
            MapType.SIMPLE_RING: {
                "name": "Simple Ring",
                "description": "6 territories in a circular pattern. Perfect for beginners.",
                "territories": 6,
                "complexity": "Easy"
            },
            MapType.CROSS_PATTERN: {
                "name": "Cross Pattern", 
                "description": "9 territories with a central hub. Strategic positioning is key.",
                "territories": 9,
                "complexity": "Medium"
            },
            MapType.COMPLEX_NETWORK: {
                "name": "Complex Network",
                "description": "12 territories with intricate connections. For experienced players.",
                "territories": 12,
                "complexity": "Hard"
            }
        }
        
        # UI properties
        self.colors = {
            'background': (30, 30, 50),
            'title': (255, 255, 255),
            'option_bg': (60, 60, 80),
            'option_selected': (100, 150, 200),
            'option_border': (150, 150, 150),
            'text': (200, 200, 200),
            'description': (150, 150, 150)
        }
        
        # Fonts
        self.font_title = pygame.font.Font(None, 48)
        self.font_option = pygame.font.Font(None, 32)
        self.font_description = pygame.font.Font(None, 20)
        self.font_small = pygame.font.Font(None, 16)
        
        # Layout
        self.title_y = 80
        self.option_start_y = 200
        self.option_height = 120
        self.option_spacing = 20
        self.option_width = 600
        self.option_x = (width - self.option_width) // 2
        
        # AI Player Selector layout
        self.ai_selector_y = self.option_start_y + len(MapType) * (self.option_height + self.option_spacing) + 30
        self.ai_selector_height = 60
        self.ai_selector_width = 400
        self.ai_selector_x = (width - self.ai_selector_width) // 2
        
        # Button layout
        self.button_width = 40
        self.button_height = 40
        self.button_y = self.ai_selector_y + (self.ai_selector_height - self.button_height) // 2
        
        # Calculate button positions
        self.minus_button_x = self.ai_selector_x + 20
        self.plus_button_x = self.ai_selector_x + self.ai_selector_width - self.button_width - 20
        
        # Calculate option positions
        self.option_rects = []
        for i, map_type in enumerate(MapType):
            y = self.option_start_y + i * (self.option_height + self.option_spacing)
            rect = pygame.Rect(self.option_x, y, self.option_width, self.option_height)
            self.option_rects.append((map_type, rect))
    
    def handle_event(self, event) -> bool:
        """Handle pygame events. Returns True if map was selected."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                self.selected_map = MapType.SIMPLE_RING
                return True
            elif event.key == pygame.K_2:
                self.selected_map = MapType.CROSS_PATTERN
                return True
            elif event.key == pygame.K_3:
                self.selected_map = MapType.COMPLEX_NETWORK
                return True
            elif event.key == pygame.K_5:  # Decrement AI count
                self.ai_player_count = max(1, self.ai_player_count - 1)
                return False
            elif event.key == pygame.K_6:  # Increment AI count
                self.ai_player_count = min(4, self.ai_player_count + 1)
                return False
            elif event.key == pygame.K_MINUS:  # Alternative decrement
                self.ai_player_count = max(1, self.ai_player_count - 1)
                return False
            elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:  # Alternative increment
                self.ai_player_count = min(4, self.ai_player_count + 1)
                return False
            elif event.key == pygame.K_ESCAPE:
                return False  # Exit game
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                mouse_pos = event.pos
                
                # Check map option clicks
                for map_type, rect in self.option_rects:
                    if rect.collidepoint(mouse_pos):
                        self.selected_map = map_type
                        return True
                
                # Check AI selector button clicks
                minus_rect = pygame.Rect(self.minus_button_x, self.button_y, self.button_width, self.button_height)
                plus_rect = pygame.Rect(self.plus_button_x, self.button_y, self.button_width, self.button_height)
                
                if minus_rect.collidepoint(mouse_pos):
                    self.ai_player_count = max(1, self.ai_player_count - 1)
                    return False
                elif plus_rect.collidepoint(mouse_pos):
                    self.ai_player_count = min(4, self.ai_player_count + 1)
                    return False
        
        return False
    
    def render(self, screen: pygame.Surface) -> None:
        """Render the map selector screen."""
        screen.fill(self.colors['background'])
        
        # Title
        title_text = self.font_title.render("Select Map", True, self.colors['title'])
        title_rect = title_text.get_rect(center=(self.width // 2, self.title_y))
        screen.blit(title_text, title_rect)
        
        # Instructions
        instructions = [
            "Choose your battlefield:",
            "Press 1, 2, or 3 to select, or click on a map option",
            "Click +/- buttons or press 5/6 to adjust AI players (1-4)",
            "Press ESC to exit"
        ]
        
        for i, instruction in enumerate(instructions):
            inst_text = self.font_description.render(instruction, True, self.colors['text'])
            inst_rect = inst_text.get_rect(center=(self.width // 2, self.title_y + 40 + i * 25))
            screen.blit(inst_text, inst_rect)
        
        # Map options
        for i, (map_type, rect) in enumerate(self.option_rects):
            self._render_map_option(screen, map_type, rect, i + 1)
        
        # AI Player Selector
        self._render_ai_selector(screen)
        
        # Update the display
        pygame.display.flip()
    
    def _render_map_option(self, screen: pygame.Surface, map_type: MapType, rect: pygame.Rect, number: int) -> None:
        """Render a single map option."""
        info = self.map_info[map_type]
        
        # Background
        color = self.colors['option_bg']
        pygame.draw.rect(screen, color, rect)
        pygame.draw.rect(screen, self.colors['option_border'], rect, 2)
        
        # Map number
        number_text = self.font_option.render(f"{number}.", True, self.colors['text'])
        number_rect = number_text.get_rect(midleft=(rect.x + 20, rect.y + rect.height // 2))
        screen.blit(number_text, number_rect)
        
        # Map name
        name_text = self.font_option.render(info['name'], True, self.colors['text'])
        name_rect = name_text.get_rect(midleft=(rect.x + 60, rect.y + 30))
        screen.blit(name_text, name_rect)
        
        # Description
        desc_text = self.font_description.render(info['description'], True, self.colors['description'])
        desc_rect = desc_text.get_rect(midleft=(rect.x + 60, rect.y + 55))
        screen.blit(desc_text, desc_rect)
        
        # Stats
        stats_text = f"Territories: {info['territories']} | Complexity: {info['complexity']}"
        stats_surface = self.font_small.render(stats_text, True, self.colors['description'])
        stats_rect = stats_surface.get_rect(midleft=(rect.x + 60, rect.y + 80))
        screen.blit(stats_surface, stats_rect)
        
        # Preview (simple visual representation)
        self._render_map_preview(screen, map_type, rect)
    
    def _render_map_preview(self, screen: pygame.Surface, map_type: MapType, rect: pygame.Rect) -> None:
        """Render a simple preview of the map layout."""
        preview_x = rect.right - 150
        preview_y = rect.y + 20
        preview_size = 80
        
        # Create a temporary map to get territory positions
        temp_map = Map()
        temp_map.create_map(map_type)
        
        # Scale positions to fit preview
        territories = temp_map.get_all_territories()
        if not territories:
            return
        
        # Find bounds
        min_x = min(t.x for t in territories)
        max_x = max(t.x for t in territories)
        min_y = min(t.y for t in territories)
        max_y = max(t.y for t in territories)
        
        # Scale factor
        scale_x = preview_size / max(max_x - min_x, 1)
        scale_y = preview_size / max(max_y - min_y, 1)
        scale = min(scale_x, scale_y) * 0.8
        
        # Draw connections first
        for territory in territories:
            connected = temp_map.get_connected_territories(territory.id)
            for connected_id in connected:
                connected_territory = temp_map.get_territory(connected_id)
                if connected_territory:
                    start_x = preview_x + (territory.x - min_x) * scale
                    start_y = preview_y + (territory.y - min_y) * scale
                    end_x = preview_x + (connected_territory.x - min_x) * scale
                    end_y = preview_y + (connected_territory.y - min_y) * scale
                    pygame.draw.line(screen, self.colors['option_border'], 
                                   (start_x, start_y), (end_x, end_y), 1)
        
        # Draw territories
        for territory in territories:
            x = preview_x + (territory.x - min_x) * scale
            y = preview_y + (territory.y - min_y) * scale
            pygame.draw.circle(screen, self.colors['text'], (int(x), int(y)), 3)
    
    def _render_ai_selector(self, screen: pygame.Surface) -> None:
        """Render the AI player count selector."""
        rect = pygame.Rect(self.ai_selector_x, self.ai_selector_y, self.ai_selector_width, self.ai_selector_height)
        
        # Background
        pygame.draw.rect(screen, self.colors['option_bg'], rect)
        pygame.draw.rect(screen, self.colors['option_border'], rect, 2)
        
        # Label
        label_text = self.font_option.render("AI Players:", True, self.colors['text'])
        label_rect = label_text.get_rect(midleft=(rect.x + 80, rect.y + rect.height // 2))
        screen.blit(label_text, label_rect)
        
        # Count display
        count_text = self.font_option.render(str(self.ai_player_count), True, self.colors['option_selected'])
        count_rect = count_text.get_rect(center=(rect.centerx, rect.y + rect.height // 2))
        screen.blit(count_text, count_rect)
        
        # Minus button
        minus_rect = pygame.Rect(self.minus_button_x, self.button_y, self.button_width, self.button_height)
        pygame.draw.rect(screen, self.colors['option_bg'], minus_rect)
        pygame.draw.rect(screen, self.colors['option_border'], minus_rect, 2)
        
        minus_text = self.font_option.render("-", True, self.colors['text'])
        minus_text_rect = minus_text.get_rect(center=minus_rect.center)
        screen.blit(minus_text, minus_text_rect)
        
        # Plus button
        plus_rect = pygame.Rect(self.plus_button_x, self.button_y, self.button_width, self.button_height)
        pygame.draw.rect(screen, self.colors['option_bg'], plus_rect)
        pygame.draw.rect(screen, self.colors['option_border'], plus_rect, 2)
        
        plus_text = self.font_option.render("+", True, self.colors['text'])
        plus_text_rect = plus_text.get_rect(center=plus_rect.center)
        screen.blit(plus_text, plus_text_rect)
    
    def get_selected_map(self) -> Optional[MapType]:
        """Get the currently selected map type."""
        return self.selected_map
    
    def get_ai_player_count(self) -> int:
        """Get the currently selected AI player count."""
        return self.ai_player_count
