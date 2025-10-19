"""
Map editor renderer for displaying the editor interface.
"""
import pygame
from typing import Tuple, Optional
from game.map_editor_state import MapEditorState, EditorMode
from game.map import Territory
from graphics.renderer import Renderer
from graphics.map_editor_toolbar import MapEditorToolbar


class MapEditorRenderer:
    """Renders the map editor interface."""
    
    def __init__(self, base_renderer: Renderer):
        self.base_renderer = base_renderer
        self.toolbar_height = 100  # Updated to match toolbar
        self.canvas_y_offset = 100  # Updated to match toolbar
        self.canvas_width = base_renderer.width
        self.canvas_height = base_renderer.height - self.toolbar_height
        
        # Colors specific to editor
        self.editor_colors = {
            'canvas_background': (30, 30, 30),
            'territory_neutral': (150, 150, 150),
            'territory_selected': (255, 255, 0),  # Yellow for selected territory
            'edge_preview_valid': (0, 255, 0),    # Green for valid edge
            'edge_preview_invalid': (255, 0, 0),  # Red for invalid edge
            'continent_overlay': (100, 100, 100, 50)  # Semi-transparent
        }
    
    def render_editor(self, state: MapEditorState, toolbar: MapEditorToolbar) -> None:
        """Render the full editor view."""
        # Clear screen
        self.base_renderer.screen.fill(self.base_renderer.colors['background'])
        
        # Render toolbar
        toolbar.render(self.base_renderer.screen, state.current_mode, 
                      state.get_current_continent_color(), state)
        
        # Render map canvas
        self._render_map_canvas(state)
        
        # Render special highlights
        self._render_special_highlights(state)
        
        pygame.display.flip()
    
    def _render_map_canvas(self, state: MapEditorState) -> None:
        """Render the map canvas area."""
        # Draw canvas background
        canvas_rect = pygame.Rect(0, self.canvas_y_offset, 
                                self.canvas_width, self.canvas_height)
        pygame.draw.rect(self.base_renderer.screen, 
                        self.editor_colors['canvas_background'], canvas_rect)
        
        # Render connections first (so they appear behind territories)
        self._render_connections(state.working_map)
        
        # Render territories
        self._render_territories_in_editor(state)
        
        # Render continent overlay
        self._render_continent_overlay(state)
    
    def _render_connections(self, map_obj) -> None:
        """Render connections between territories."""
        for territory in map_obj.get_all_territories():
            connected_territories = map_obj.get_connected_territories(territory.id)
            
            for connected_id in connected_territories:
                connected_territory = map_obj.get_territory(connected_id)
                if connected_territory:
                    # Use neutral color for connections in editor
                    connection_color = self.base_renderer.colors['connection']
                    
                    # Draw line between territories
                    start_pos = (territory.x, territory.y + self.canvas_y_offset)
                    end_pos = (connected_territory.x, connected_territory.y + self.canvas_y_offset)
                    pygame.draw.line(self.base_renderer.screen, connection_color, 
                                   start_pos, end_pos, 2)
    
    def _render_territories_in_editor(self, state: MapEditorState) -> None:
        """Render territories with editor-specific styling."""
        for territory in state.working_map.get_all_territories():
            self._render_territory_in_editor(territory, state)
    
    def _render_territory_in_editor(self, territory: Territory, state: MapEditorState) -> None:
        """Render a single territory in the editor."""
        # Adjust position for canvas offset
        x = territory.x
        y = territory.y + self.canvas_y_offset
        
        # Determine territory color
        if territory.id == state.selected_territory_for_edge:
            # Selected territory for edge creation
            color = self.editor_colors['territory_selected']
        else:
            # Neutral color for editor
            color = self.editor_colors['territory_neutral']
        
        # Draw territory circle
        pygame.draw.circle(self.base_renderer.screen, color, (x, y), 
                          self.base_renderer.territory_radius)
        
        # Draw continent color border if assigned
        continent = state.working_map.get_continent_for_territory(territory.id)
        if continent:
            pygame.draw.circle(self.base_renderer.screen, continent.color, 
                             (x, y), self.base_renderer.territory_radius, 3)
        else:
            # Default border
            pygame.draw.circle(self.base_renderer.screen, 
                             self.base_renderer.colors['territory_border'], 
                             (x, y), self.base_renderer.territory_radius, 2)
        
        # Draw territory name
        name_text = self.base_renderer.font_small.render(territory.name, True, 
                                                        self.base_renderer.colors['text'])
        name_rect = name_text.get_rect(center=(x, y - 40))
        self.base_renderer.screen.blit(name_text, name_rect)
        
        # Draw territory ID (smaller text)
        id_text = self.base_renderer.font_small.render(territory.id, True, 
                                                     self.base_renderer.colors['text'])
        id_rect = id_text.get_rect(center=(x, y + 35))
        self.base_renderer.screen.blit(id_text, id_rect)
    
    def _render_continent_overlay(self, state: MapEditorState) -> None:
        """Render continent overlay (subtle colored regions)."""
        # This is a simplified version - in a full implementation,
        # you might want to draw filled regions for each continent
        pass
    
    def _render_special_highlights(self, state: MapEditorState) -> None:
        """Render special highlights like selected territories."""
        if state.current_mode == EditorMode.ADD_EDGE and state.selected_territory_for_edge:
            territory = state.working_map.get_territory(state.selected_territory_for_edge)
            if territory:
                # Draw yellow ring around selected territory
                x = territory.x
                y = territory.y + self.canvas_y_offset
                pygame.draw.circle(self.base_renderer.screen, 
                                 self.editor_colors['territory_selected'], 
                                 (x, y), self.base_renderer.territory_radius + 5, 3)
    
    def render_edge_preview(self, start_pos: Tuple[int, int], 
                           current_mouse_pos: Tuple[int, int], 
                           is_valid: bool) -> None:
        """Draw temporary line while creating edge."""
        # Adjust positions for canvas offset
        start_x, start_y = start_pos
        start_y += self.canvas_y_offset
        
        mouse_x, mouse_y = current_mouse_pos
        
        # Determine line color
        line_color = (self.editor_colors['edge_preview_valid'] if is_valid 
                     else self.editor_colors['edge_preview_invalid'])
        
        # Draw dotted line from start to mouse
        self._draw_dotted_line(self.base_renderer.screen, line_color,
                             (start_x, start_y), (mouse_x, mouse_y), 2)
    
    def _draw_dotted_line(self, surface: pygame.Surface, color: Tuple[int, int, int],
                         start_pos: Tuple[int, int], end_pos: Tuple[int, int], 
                         thickness: int) -> None:
        """Draw a dotted line between two points."""
        x1, y1 = start_pos
        x2, y2 = end_pos
        
        # Calculate line properties
        dx = x2 - x1
        dy = y2 - y1
        distance = (dx * dx + dy * dy) ** 0.5
        
        if distance == 0:
            return
        
        # Normalize direction
        dx /= distance
        dy /= distance
        
        # Draw dotted line
        dash_length = 10
        gap_length = 5
        
        current_distance = 0
        while current_distance < distance:
            # Draw dash
            dash_start_x = x1 + dx * current_distance
            dash_start_y = y1 + dy * current_distance
            dash_end_x = x1 + dx * min(current_distance + dash_length, distance)
            dash_end_y = y1 + dy * min(current_distance + dash_length, distance)
            
            pygame.draw.line(surface, color, 
                           (int(dash_start_x), int(dash_start_y)),
                           (int(dash_end_x), int(dash_end_y)), thickness)
            
            current_distance += dash_length + gap_length
    
    def get_canvas_position(self, screen_pos: Tuple[int, int]) -> Tuple[int, int]:
        """Convert screen position to canvas position."""
        return (screen_pos[0], screen_pos[1] - self.canvas_y_offset)
    
    def is_position_in_canvas(self, pos: Tuple[int, int]) -> bool:
        """Check if position is within the canvas area."""
        x, y = pos
        return (0 <= x <= self.canvas_width and 
                self.canvas_y_offset <= y <= self.canvas_height + self.canvas_y_offset)
