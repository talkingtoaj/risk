"""
Map editor toolbar UI component.
"""
import pygame
from typing import List, Optional, Tuple
from game.map_editor_state import EditorMode, MapEditorState
from graphics.editor_ui import (
    EditorToolButton, Button,
    draw_add_territory_icon, draw_remove_territory_icon, draw_add_edge_icon,
    draw_rename_icon, draw_add_continent_icon, draw_remove_continent_icon
)


class MapEditorToolbar:
    """Toolbar for the map editor with tool buttons and controls."""
    
    def __init__(self, screen_width: int = 1000, toolbar_height: int = 100):  # Fixed: 1000 wide
        self.screen_width = screen_width
        self.toolbar_height = toolbar_height
        self.rect = pygame.Rect(0, 0, screen_width, toolbar_height)
        
        # Tool buttons
        self.tool_buttons: List[EditorToolButton] = []
        self._create_tool_buttons()
        
        # Control buttons
        self.continent_plus_button = Button("+", pygame.Rect(screen_width - 160, 10, 40, 40))
        self.continent_minus_button = Button("-", pygame.Rect(screen_width - 110, 10, 40, 40))
        self.save_button = Button("Save", pygame.Rect(screen_width - 60, 10, 60, 40))
        self.back_button = Button("Back", pygame.Rect(screen_width - 30, 10, 60, 40))
        
        # Status text area
        self.status_rect = pygame.Rect(10, 70, screen_width - 20, 25)
        
        # Colors
        self.colors = {
            'background': (60, 60, 60),
            'border': (100, 100, 100),
            'text': (255, 255, 255),
            'status_background': (40, 40, 40)
        }
    
    def _create_tool_buttons(self) -> None:
        """Create all tool buttons."""
        tools = [
            (EditorMode.ADD_TERRITORY, draw_add_territory_icon),
            (EditorMode.REMOVE_TERRITORY, draw_remove_territory_icon),
            (EditorMode.ADD_EDGE, draw_add_edge_icon),
            (EditorMode.RENAME_TERRITORY, draw_rename_icon),
            (EditorMode.ADD_CONTINENT_TERRITORY, draw_add_continent_icon),
            (EditorMode.REMOVE_CONTINENT_TERRITORY, draw_remove_continent_icon),
        ]
        
        button_width = 100  # Increased width
        button_height = 60  # Increased height
        start_x = 10
        start_y = 10
        
        for i, (mode, icon_renderer) in enumerate(tools):
            button_rect = pygame.Rect(
                start_x + i * (button_width + 5),
                start_y,
                button_width,
                button_height
            )
            button = EditorToolButton(mode, icon_renderer, button_rect)
            self.tool_buttons.append(button)
    
    def render(self, screen: pygame.Surface, current_mode: EditorMode, 
               current_continent_color: Tuple[int, int, int], 
               state: MapEditorState) -> None:
        """Render the toolbar."""
        # Draw background
        pygame.draw.rect(screen, self.colors['background'], self.rect)
        pygame.draw.line(screen, self.colors['border'], 
                        (0, self.toolbar_height), (self.screen_width, self.toolbar_height), 2)
        
        # Render tool buttons
        for button in self.tool_buttons:
            button.set_selected(button.mode == current_mode)
            button.render(screen)
        
        # Render control buttons
        self.continent_plus_button.render(screen)
        self.continent_minus_button.render(screen)
        self.save_button.render(screen)
        self.back_button.render(screen)
        
        # Render continent color indicator
        color_rect = pygame.Rect(self.screen_width - 200, 55, 25, 25)
        pygame.draw.rect(screen, current_continent_color, color_rect)
        pygame.draw.rect(screen, self.colors['border'], color_rect, 2)
        
        # Render continent info
        font = pygame.font.Font(None, 18)
        continent_text = f"Continent {state.current_continent_index + 1}"
        continent_surface = font.render(continent_text, True, self.colors['text'])
        screen.blit(continent_surface, (self.screen_width - 170, 60))
        
        # Render status text
        self._render_status_text(screen, current_mode, state)
    
    def _render_status_text(self, screen: pygame.Surface, current_mode: EditorMode, 
                           state: MapEditorState) -> None:
        """Render the status text below the toolbar."""
        # Draw status background
        pygame.draw.rect(screen, self.colors['status_background'], self.status_rect)
        
        # Get status text
        status_text = self._get_status_text(current_mode, state)
        
        # Render status text
        font = pygame.font.Font(None, 16)
        text_surface = font.render(status_text, True, self.colors['text'])
        text_rect = text_surface.get_rect(center=self.status_rect.center)
        screen.blit(text_surface, text_rect)
    
    def _get_status_text(self, mode: EditorMode, state: MapEditorState) -> str:
        """Get the status text for the current mode."""
        if mode == EditorMode.ADD_TERRITORY:
            return "Mode: Add Territory - Click anywhere to add a new territory"
        elif mode == EditorMode.REMOVE_TERRITORY:
            return "Mode: Remove Territory - Click a territory to remove it"
        elif mode == EditorMode.ADD_EDGE:
            if state.selected_territory_for_edge:
                return f"Mode: Add Edge - Select end territory (from {state.selected_territory_for_edge})"
            else:
                return "Mode: Add Edge - Select start territory"
        elif mode == EditorMode.RENAME_TERRITORY:
            return "Mode: Rename Territory - Click a territory to rename it"
        elif mode == EditorMode.ADD_CONTINENT_TERRITORY:
            return f"Mode: Add to Continent - Click a territory to add to Continent {state.current_continent_index + 1}"
        elif mode == EditorMode.REMOVE_CONTINENT_TERRITORY:
            return f"Mode: Remove from Continent - Click a territory to remove from Continent {state.current_continent_index + 1}"
        else:
            return f"Mode: {mode.value}"
    
    def handle_click(self, pos: Tuple[int, int]) -> Optional[str]:
        """Handle click on toolbar. Returns action string or None."""
        # Check tool buttons
        for button in self.tool_buttons:
            if button.is_clicked(pos):
                return f"mode_{button.mode.value}"
        
        # Check control buttons
        if self.continent_plus_button.is_clicked(pos):
            return "continent_plus"
        elif self.continent_minus_button.is_clicked(pos):
            return "continent_minus"
        elif self.save_button.is_clicked(pos):
            return "save"
        elif self.back_button.is_clicked(pos):
            return "back"
        
        return None
    
    def handle_mouse_motion(self, pos: Tuple[int, int]) -> None:
        """Handle mouse motion for hover effects."""
        # Update tool button hover states
        for button in self.tool_buttons:
            button.set_hovered(button.is_clicked(pos))
        
        # Update control button hover states
        self.continent_plus_button.set_hovered(self.continent_plus_button.is_clicked(pos))
        self.continent_minus_button.set_hovered(self.continent_minus_button.is_clicked(pos))
        self.save_button.set_hovered(self.save_button.is_clicked(pos))
        self.back_button.set_hovered(self.back_button.is_clicked(pos))
