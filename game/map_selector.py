"""
Map selector system for choosing different map layouts.
"""
import pygame
from typing import Optional, Dict, List, Tuple
from enum import Enum
from graphics.scenario_browser import ScenarioBrowser
from .map import MapType, Map
from .map_serializer import MapSerializer


class MapSelector:
    """Handles map selection UI and logic."""
    
    def __init__(self, width: int = 1000, height: int = 800):  # Fixed: 1000 wide, 800 tall
        self.width = width
        self.height = height
        self.selected_map: Optional[MapType] = None
        self.selected_custom_map: Optional[str] = None
        self.selected_scenario: Optional[str] = None  # New: selected custom scenario
        self.scenario_browser: Optional[ScenarioBrowser] = None  # New: scenario browser instance
        self.ai_player_count: int = 1  # Default to 1 AI player
        
        # Map serializer for custom maps
        self.serializer = MapSerializer()
        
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
        
        # 2-button layout for scenario browser and map editor
        self.button_y = self.option_start_y + len(MapType) * (self.option_height + self.option_spacing) + 30
        self.button_height = 60
        self.button_width = 150
        self.button_spacing = 20
        self.total_buttons_width = 2 * self.button_width + self.button_spacing
        self.buttons_start_x = (width - self.total_buttons_width) // 2
        
        # Individual button positions (2 buttons)
        self.scenario_browser_button_x = self.buttons_start_x
        self.editor_button_x = self.buttons_start_x + self.button_width + self.button_spacing
        
        # AI Player Selector layout
        self.ai_selector_y = self.button_y + self.button_height + 20
        self.ai_selector_height = 60
        self.ai_selector_width = 400
        self.ai_selector_x = (width - self.ai_selector_width) // 2
        
        # AI selector button layout (smaller buttons for +/-)
        self.ai_button_width = 40
        self.ai_button_height = 40
        self.ai_button_y = self.ai_selector_y + (self.ai_selector_height - self.ai_button_height) // 2
        
        # Calculate AI button positions
        self.minus_button_x = self.ai_selector_x + 20
        self.plus_button_x = self.ai_selector_x + self.ai_selector_width - self.ai_button_width - 20
        
        # Custom maps layout
        self.custom_maps_y = self.ai_selector_y + self.ai_selector_height + 30
        self.custom_maps_height = 100
        self.custom_maps_width = 600
        self.custom_maps_x = (width - self.custom_maps_width) // 2
        
        # Load custom maps
        self.custom_maps = self.serializer.list_available_maps()
        self.custom_map_rects = []
        
        # Calculate option positions
        self.option_rects = []
        for i, map_type in enumerate(MapType):
            y = self.option_start_y + i * (self.option_height + self.option_spacing)
            rect = pygame.Rect(self.option_x, y, self.option_width, self.option_height)
            self.option_rects.append((map_type, rect))
    
    def handle_event(self, event) -> bool:
        """Handle pygame events. Returns True if map was selected."""
        # Handle scenario browser if active
        if self.scenario_browser:
            result = self.scenario_browser.handle_event(event)
            if result == "back":
                self.scenario_browser = None
                return False
            elif result == "load_scenario":
                # Load scenario and start game
                # Make sure we have the selected scenario from the browser
                if not self.selected_scenario and self.scenario_browser:
                    self.selected_scenario = self.scenario_browser.get_selected_scenario()
                self.scenario_browser = None
                return "load_scenario"  # Special return value to start game
            elif result and result != "back" and result != "load_scenario":
                # Scenario selected
                self.selected_scenario = result
                self.scenario_browser = None
                return True
            return False
        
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
            elif event.key == pygame.K_4:  # Open scenario browser
                self.scenario_browser = ScenarioBrowser(self.width, self.height)
                return False
            elif event.key == pygame.K_6:  # Map Editor
                return "editor"  # Special return value for map editor
            elif event.key == pygame.K_MINUS:  # Decrement AI count
                self.ai_player_count = max(1, self.ai_player_count - 1)
                return False
            elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:  # Increment AI count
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
                
                # Check scenario browser button
                scenario_browser_rect = pygame.Rect(self.scenario_browser_button_x, self.button_y, 
                                                 self.button_width, self.button_height)
                if scenario_browser_rect.collidepoint(mouse_pos):
                    self.scenario_browser = ScenarioBrowser(self.width, self.height)
                    return False
                
                
                # Check map editor button
                editor_rect = pygame.Rect(self.editor_button_x, self.button_y, 
                                        self.button_width, self.button_height)
                if editor_rect.collidepoint(mouse_pos):
                    return "editor"  # Special return value for map editor
                
                # Check custom map clicks
                for i, (map_name, rect) in enumerate(self.custom_map_rects):
                    if rect.collidepoint(mouse_pos):
                        self.selected_custom_map = map_name
                        return True
                
                # Check AI selector button clicks
                minus_rect = pygame.Rect(self.minus_button_x, self.ai_button_y, self.ai_button_width, self.ai_button_height)
                plus_rect = pygame.Rect(self.plus_button_x, self.ai_button_y, self.ai_button_width, self.ai_button_height)
                
                if minus_rect.collidepoint(mouse_pos):
                    self.ai_player_count = max(1, self.ai_player_count - 1)
                    return False
                elif plus_rect.collidepoint(mouse_pos):
                    self.ai_player_count = min(4, self.ai_player_count + 1)
                    return False
        
        return False
    
    def render(self, screen: pygame.Surface) -> None:
        """Render the map selector screen."""
        # Handle scenario browser rendering
        if self.scenario_browser:
            self.scenario_browser.render(screen)
            return
        
        screen.fill(self.colors['background'])
        
        # Title
        title_text = self.font_title.render("Select Map", True, self.colors['title'])
        title_rect = title_text.get_rect(center=(self.width // 2, self.title_y))
        screen.blit(title_text, title_rect)
        
        # Instructions
        instructions = [
            "Choose your battlefield:",
            "Press 1, 2, or 3 to select base maps, or click on a map option",
            "Press 4 to browse custom scenarios, Press 6 to create custom maps",
            "Click +/- buttons or press +/- to adjust AI players (1-4)",
            "Press ESC to exit"
        ]
        
        for i, instruction in enumerate(instructions):
            inst_text = self.font_description.render(instruction, True, self.colors['text'])
            inst_rect = inst_text.get_rect(center=(self.width // 2, self.title_y + 40 + i * 25))
            screen.blit(inst_text, inst_rect)
        
        # Map options
        for i, (map_type, rect) in enumerate(self.option_rects):
            self._render_map_option(screen, map_type, rect, i + 1)
        
        # 2-button layout
        self._render_scenario_browser_button(screen)
        self._render_map_editor_button(screen)
        
        # AI Player Selector
        self._render_ai_selector(screen)
        
        # Custom Maps
        self._render_custom_maps(screen)
        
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
        minus_rect = pygame.Rect(self.minus_button_x, self.ai_button_y, self.ai_button_width, self.ai_button_height)
        pygame.draw.rect(screen, self.colors['option_bg'], minus_rect)
        pygame.draw.rect(screen, self.colors['option_border'], minus_rect, 2)
        
        minus_text = self.font_option.render("-", True, self.colors['text'])
        minus_text_rect = minus_text.get_rect(center=minus_rect.center)
        screen.blit(minus_text, minus_text_rect)
        
        # Plus button
        plus_rect = pygame.Rect(self.plus_button_x, self.ai_button_y, self.ai_button_width, self.ai_button_height)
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
    
    def get_selected_scenario(self) -> Optional[str]:
        """Get the currently selected scenario."""
        return self.selected_scenario
    
    def get_selected_custom_map(self) -> Optional[str]:
        """Get the currently selected custom map."""
        return self.selected_custom_map
    
    def load_custom_map(self, filename: str) -> Optional[Map]:
        """Load a custom map from file."""
        try:
            return self.serializer.load_map(filename)
        except Exception as e:
            print(f"Error loading custom map {filename}: {e}")
            return None
    
    def _render_scenario_browser_button(self, screen: pygame.Surface) -> None:
        """Render the scenario browser button."""
        rect = pygame.Rect(self.scenario_browser_button_x, self.button_y, 
                          self.button_width, self.button_height)
        
        # Background
        pygame.draw.rect(screen, self.colors['option_bg'], rect)
        pygame.draw.rect(screen, self.colors['option_border'], rect, 2)
        
        # Button text
        button_text = self.font_option.render("Other", True, self.colors['text'])
        button_rect = button_text.get_rect(center=rect.center)
        screen.blit(button_text, button_rect)
        
        # Shortcut text
        shortcut_text = self.font_small.render("(Press 4)", True, self.colors['description'])
        shortcut_rect = shortcut_text.get_rect(center=(rect.centerx, rect.bottom - 15))
        screen.blit(shortcut_text, shortcut_rect)
    
    def _render_map_editor_button(self, screen: pygame.Surface) -> None:
        """Render the map editor button."""
        rect = pygame.Rect(self.editor_button_x, self.button_y, 
                          self.button_width, self.button_height)
        
        # Background
        pygame.draw.rect(screen, self.colors['option_bg'], rect)
        pygame.draw.rect(screen, self.colors['option_border'], rect, 2)
        
        # Button text
        button_text = self.font_option.render("Map Editor", True, self.colors['text'])
        button_rect = button_text.get_rect(center=rect.center)
        screen.blit(button_text, button_rect)
        
        # Shortcut text
        shortcut_text = self.font_small.render("(Press 6)", True, self.colors['description'])
        shortcut_rect = shortcut_text.get_rect(center=(rect.centerx, rect.bottom - 15))
        screen.blit(shortcut_text, shortcut_rect)
    
    def _render_custom_maps(self, screen: pygame.Surface) -> None:
        """Render custom maps section."""
        if not self.custom_maps:
            return
        
        # Section title
        title_text = self.font_option.render("Custom Maps:", True, self.colors['text'])
        title_rect = title_text.get_rect(center=(self.width // 2, self.custom_maps_y))
        screen.blit(title_text, title_rect)
        
        # Custom map buttons
        self.custom_map_rects = []
        button_width = 120
        button_height = 30
        button_spacing = 10
        buttons_per_row = 5
        
        start_x = self.custom_maps_x
        start_y = self.custom_maps_y + 30
        
        for i, map_name in enumerate(self.custom_maps):
            row = i // buttons_per_row
            col = i % buttons_per_row
            
            x = start_x + col * (button_width + button_spacing)
            y = start_y + row * (button_height + button_spacing)
            
            rect = pygame.Rect(x, y, button_width, button_height)
            self.custom_map_rects.append((map_name, rect))
            
            # Background
            pygame.draw.rect(screen, self.colors['option_bg'], rect)
            pygame.draw.rect(screen, self.colors['option_border'], rect, 1)
            
            # Map name (truncated if too long)
            display_name = map_name[:12] + "..." if len(map_name) > 12 else map_name
            map_text = self.font_small.render(display_name, True, self.colors['text'])
            map_rect = map_text.get_rect(center=rect.center)
            screen.blit(map_text, map_rect)
