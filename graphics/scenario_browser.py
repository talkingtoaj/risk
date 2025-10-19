"""
Scenario browser for selecting custom maps to import.
"""
import pygame
import os
from typing import Optional, List, Tuple
from game.map_serializer import MapSerializer


class ScenarioBrowser:
    """Browser for selecting custom scenario files."""
    
    def __init__(self, width: int = 1000, height: int = 800):
        self.width = width
        self.height = height
        self.selected_scenario: Optional[str] = None
        self.scenarios: List[str] = []
        self.scenario_rects: List[Tuple[str, pygame.Rect]] = []
        
        # Serializer for listing scenarios
        self.serializer = MapSerializer()
        
        # UI properties
        self.colors = {
            'background': (20, 20, 40),
            'title': (255, 255, 255),
            'option_bg': (50, 50, 70),
            'option_selected': (100, 150, 200),
            'option_border': (120, 120, 120),
            'text': (200, 200, 200),
            'description': (150, 150, 150),
            'button': (80, 80, 100),
            'button_hover': (120, 120, 140)
        }
        
        # Fonts
        self.font_title = pygame.font.Font(None, 48)
        self.font_option = pygame.font.Font(None, 32)
        self.font_description = pygame.font.Font(None, 20)
        self.font_small = pygame.font.Font(None, 16)
        
        # Layout
        self.title_y = 60
        self.scenarios_start_y = 150
        self.scenario_height = 50
        self.scenario_spacing = 10
        self.scenario_width = 800
        self.scenario_x = (width - self.scenario_width) // 2
        
        # Buttons
        self.button_height = 50
        self.button_width = 120
        self.button_spacing = 20
        self.buttons_y = height - 100
        
        # Load scenarios
        self._load_scenarios()
    
    def _load_scenarios(self) -> None:
        """Load available scenario files."""
        self.scenarios = self.serializer.list_available_maps()
        self.scenario_rects = []
        
        # Calculate scenario positions
        for i, scenario in enumerate(self.scenarios):
            y = self.scenarios_start_y + i * (self.scenario_height + self.scenario_spacing)
            rect = pygame.Rect(self.scenario_x, y, self.scenario_width, self.scenario_height)
            self.scenario_rects.append((scenario, rect))
    
    def handle_event(self, event) -> Optional[str]:
        """Handle pygame events. Returns 'back' to go back, 'load_scenario' to start game, or scenario name if selected."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "back"
            elif event.key == pygame.K_RETURN and self.selected_scenario:
                return "load_scenario"  # Special return value to start game
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                mouse_pos = event.pos
                
                # Check scenario clicks
                for scenario, rect in self.scenario_rects:
                    if rect.collidepoint(mouse_pos):
                        self.selected_scenario = scenario
                        return None
                
                # Check buttons
                back_button_x = self.width // 2 - self.button_width - self.button_spacing // 2
                load_button_x = self.width // 2 + self.button_spacing // 2
                
                back_rect = pygame.Rect(back_button_x, self.buttons_y, self.button_width, self.button_height)
                load_rect = pygame.Rect(load_button_x, self.buttons_y, self.button_width, self.button_height)
                
                if back_rect.collidepoint(mouse_pos):
                    return "back"
                elif load_rect.collidepoint(mouse_pos) and self.selected_scenario:
                    return "load_scenario"  # Special return value to start game
        
        return None
    
    def render(self, screen: pygame.Surface) -> None:
        """Render the scenario browser screen."""
        screen.fill(self.colors['background'])
        
        # Title
        title_text = self.font_title.render("Select Custom Scenario", True, self.colors['title'])
        title_rect = title_text.get_rect(center=(self.width // 2, self.title_y))
        screen.blit(title_text, title_rect)
        
        # Instructions
        instructions = [
            "Click on a scenario file to select it, then click 'Load Scenario'",
            "Press ESC or click 'Back' to return to map selection"
        ]
        
        for i, instruction in enumerate(instructions):
            inst_text = self.font_description.render(instruction, True, self.colors['text'])
            inst_rect = inst_text.get_rect(center=(self.width // 2, self.title_y + 40 + i * 25))
            screen.blit(inst_text, inst_rect)
        
        # Scenarios list
        if not self.scenarios:
            no_scenarios_text = self.font_option.render("No custom scenarios found", True, self.colors['description'])
            no_scenarios_rect = no_scenarios_text.get_rect(center=(self.width // 2, self.scenarios_start_y + 100))
            screen.blit(no_scenarios_text, no_scenarios_rect)
        else:
            for scenario, rect in self.scenario_rects:
                self._render_scenario_option(screen, scenario, rect)
        
        # Buttons
        self._render_buttons(screen)
        
        # Update the display
        pygame.display.flip()
    
    def _render_scenario_option(self, screen: pygame.Surface, scenario: str, rect: pygame.Rect) -> None:
        """Render a single scenario option."""
        # Background color based on selection
        bg_color = self.colors['option_selected'] if scenario == self.selected_scenario else self.colors['option_bg']
        
        # Background
        pygame.draw.rect(screen, bg_color, rect)
        pygame.draw.rect(screen, self.colors['option_border'], rect, 2)
        
        # Scenario name
        name_text = self.font_option.render(scenario, True, self.colors['text'])
        name_rect = name_text.get_rect(midleft=(rect.x + 20, rect.y + rect.height // 2))
        screen.blit(name_text, name_rect)
        
        # File info
        try:
            file_path = os.path.join("scenarios", scenario)
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                size_text = f"({file_size} bytes)"
                size_surface = self.font_small.render(size_text, True, self.colors['description'])
                size_rect = size_surface.get_rect(midright=(rect.right - 20, rect.y + rect.height // 2))
                screen.blit(size_surface, size_rect)
        except:
            pass
    
    def _render_buttons(self, screen: pygame.Surface) -> None:
        """Render the action buttons."""
        back_button_x = self.width // 2 - self.button_width - self.button_spacing // 2
        load_button_x = self.width // 2 + self.button_spacing // 2
        
        # Back button
        back_rect = pygame.Rect(back_button_x, self.buttons_y, self.button_width, self.button_height)
        pygame.draw.rect(screen, self.colors['button'], back_rect)
        pygame.draw.rect(screen, self.colors['option_border'], back_rect, 2)
        
        back_text = self.font_option.render("Back", True, self.colors['text'])
        back_text_rect = back_text.get_rect(center=back_rect.center)
        screen.blit(back_text, back_text_rect)
        
        # Load button
        load_rect = pygame.Rect(load_button_x, self.buttons_y, self.button_width, self.button_height)
        load_color = self.colors['button'] if self.selected_scenario else self.colors['option_bg']
        pygame.draw.rect(screen, load_color, load_rect)
        pygame.draw.rect(screen, self.colors['option_border'], load_rect, 2)
        
        load_text = self.font_option.render("Load Scenario", True, self.colors['text'])
        load_text_rect = load_text.get_rect(center=load_rect.center)
        screen.blit(load_text, load_text_rect)
    
    def get_selected_scenario(self) -> Optional[str]:
        """Get the currently selected scenario."""
        return self.selected_scenario
