"""
Main map editor class that coordinates all editor components.
"""
import pygame
from typing import Optional
from game.map_editor_state import MapEditorState, EditorMode
from game.map_editor_handler import MapEditorHandler
from game.map_serializer import MapSerializer
from game.collision_utils import get_territory_at_position, validate_edge_creation
from graphics.map_editor_toolbar import MapEditorToolbar
from graphics.map_editor_renderer import MapEditorRenderer
from graphics.name_textbox import NameTextbox
from graphics.renderer import Renderer


class MapEditor:
    """Main map editor class that coordinates all editor components."""
    
    def __init__(self, screen_width: int = 1000, screen_height: int = 800):  # Fixed: 1000 wide, 800 tall
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Initialize components
        self.state = MapEditorState()
        self.handler = MapEditorHandler(self.state)
        self.toolbar = MapEditorToolbar(screen_width)
        self.base_renderer = Renderer(screen_width, screen_height)
        self.renderer = MapEditorRenderer(self.base_renderer)
        self.serializer = MapSerializer()
        
        # UI dialogs
        self.name_textbox: Optional[NameTextbox] = None
        
        # Mouse tracking for edge preview
        self.mouse_pos = (0, 0)
    
    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        """Handle events for the map editor. Returns 'back' if user exits."""
        # Handle name textbox if active
        if self.name_textbox and self.name_textbox.is_active():
            result = self.name_textbox.handle_event(event)
            if result:
                territory_id, new_name = result
                self._rename_territory(territory_id, new_name)
                self.name_textbox = None
                self.state.renaming_territory = None
            elif not self.name_textbox.is_active():
                # Textbox was closed without saving
                self.name_textbox = None
                self.state.renaming_territory = None
            return None
        
        # Handle keyboard shortcuts
        if event.type == pygame.KEYDOWN:
            result = self.handler.handle_keyboard_shortcut(event.key)
            if result:
                if result.startswith("mode_"):
                    mode_name = result[5:]  # Remove "mode_" prefix
                    try:
                        mode = EditorMode(mode_name)
                        self.state.set_mode(mode)
                    except ValueError:
                        pass
                elif result == "cancel":
                    pass  # Already handled by handler
                elif result == "delete":
                    pass  # Already handled by handler
                elif result == "continent_plus":
                    self.state.next_continent()
                elif result == "continent_minus":
                    self.state.previous_continent()
        
        # Handle mouse events
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                pos = event.pos
                
                # Check toolbar clicks first
                toolbar_action = self.toolbar.handle_click(pos)
                if toolbar_action:
                    return self._handle_toolbar_action(toolbar_action)
                
                # Handle canvas clicks
                if self.renderer.is_position_in_canvas(pos):
                    canvas_pos = self.renderer.get_canvas_position(pos)
                    
                    # Special handling for rename mode
                    if self.state.current_mode == EditorMode.RENAME_TERRITORY:
                        if self.handler._try_rename_territory(canvas_pos):
                            territory = self.state.working_map.get_territory(self.state.renaming_territory)
                            if territory:
                                self.name_textbox = NameTextbox(territory.id, (territory.x, territory.y))
                                self.name_textbox.set_text(territory.name)
                    else:
                        # Regular canvas click handling
                        self.handler.handle_canvas_click(pos)
        
        elif event.type == pygame.MOUSEMOTION:
            self.mouse_pos = event.pos
            self.toolbar.handle_mouse_motion(event.pos)
        
        return None
    
    def _handle_toolbar_action(self, action: str) -> Optional[str]:
        """Handle toolbar button actions."""
        if action.startswith("mode_"):
            mode_name = action[5:]  # Remove "mode_" prefix
            try:
                mode = EditorMode(mode_name)
                self.state.set_mode(mode)
            except ValueError:
                pass
        
        elif action == "continent_plus":
            self.state.next_continent()
        
        elif action == "continent_minus":
            self.state.previous_continent()
        
        elif action == "save":
            # Auto-generate filename and save immediately
            filename = self._generate_filename()
            success = self.save_map(filename)
            if success:
                print(f"Map saved as {filename}")
            else:
                print("Failed to save map")
        
        elif action == "back":
            return "back"
        
        return None
    
    def _rename_territory(self, territory_id: str, new_name: str) -> None:
        """Rename a territory."""
        territory = self.state.working_map.get_territory(territory_id)
        if territory:
            territory.name = new_name
            print(f"Renamed territory {territory_id} to {new_name}")
    
    def render(self) -> None:
        """Render the map editor."""
        # Render main editor
        self.renderer.render_editor(self.state, self.toolbar)
        
        # Render edge preview if in edge mode
        if (self.state.current_mode == EditorMode.ADD_EDGE and 
            self.state.selected_territory_for_edge):
            territory = self.state.working_map.get_territory(self.state.selected_territory_for_edge)
            if territory:
                # Check if edge would be valid
                canvas_mouse_pos = self.renderer.get_canvas_position(self.mouse_pos)
                target_territory = get_territory_at_position(canvas_mouse_pos, 
                                                           self.state.working_map.get_all_territories())
                
                is_valid = True
                if target_territory:
                    is_valid, _ = validate_edge_creation(territory, target_territory, 
                                                       self.state.working_map.get_all_territories(),
                                                       self.state.working_map)
                
                self.renderer.render_edge_preview(
                    (territory.x, territory.y), 
                    self.mouse_pos, 
                    is_valid
                )
        
        # Render dialogs on top
        if self.name_textbox and self.name_textbox.is_active():
            self.name_textbox.render(self.base_renderer.screen)
    
    def _generate_filename(self) -> str:
        """Generate a unique filename for saving the map."""
        import os
        from datetime import datetime
        
        # Create scenarios directory if it doesn't exist
        scenarios_dir = "scenarios"
        if not os.path.exists(scenarios_dir):
            os.makedirs(scenarios_dir)
        
        # Generate base filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_filename = f"custom_map_{timestamp}"
        
        # Check if file exists and add number if needed
        filename = f"{base_filename}.json"
        counter = 1
        while os.path.exists(os.path.join(scenarios_dir, filename)):
            filename = f"{base_filename}_{counter}.json"
            counter += 1
        
        return filename
    
    def save_map(self, filename: str) -> bool:
        """Save the current map to a file."""
        result = self.serializer.save_map(self.state.working_map, filename)
        return result
    
    def load_map(self, filename: str) -> bool:
        """Load a map from a file."""
        try:
            loaded_map = self.serializer.load_map(filename)
            if loaded_map:
                self.state.working_map = loaded_map
                print(f"Loaded map from {filename}")
                return True
        except Exception as e:
            print(f"Error loading map: {e}")
        return False
    
    def cleanup(self) -> None:
        """Clean up resources."""
        self.base_renderer.cleanup()
