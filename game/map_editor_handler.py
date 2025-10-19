"""
Map editor handler for processing user interactions and editing logic.
"""
from typing import Tuple, Optional, List
import pygame
from game.map_editor_state import MapEditorState, EditorMode
from game.map import Territory
from game.collision_utils import (
    territories_collide, get_territory_at_position, validate_edge_creation,
    is_position_in_bounds
)


class MapEditorHandler:
    """Handles user interactions and editing logic for the map editor."""
    
    def __init__(self, state: MapEditorState):
        self.state = state
        self.screen_width = 1000
        self.screen_height = 800  # Fixed: 1000 wide, 800 tall
        self.territory_radius = 30
        self.collision_radius = 45  # 1.5x territory radius
    
    def handle_canvas_click(self, pos: Tuple[int, int]) -> bool:
        """Handle click on main canvas based on current mode."""
        # Adjust position for canvas offset (toolbar height)
        canvas_pos = (pos[0], pos[1] - 100)  # 100 is toolbar height
        
        if self.state.current_mode == EditorMode.ADD_TERRITORY:
            return self._try_add_territory(canvas_pos)
        elif self.state.current_mode == EditorMode.REMOVE_TERRITORY:
            return self._try_remove_territory(canvas_pos)
        elif self.state.current_mode == EditorMode.ADD_EDGE:
            return self._handle_edge_click(canvas_pos)
        elif self.state.current_mode == EditorMode.RENAME_TERRITORY:
            return self._try_rename_territory(canvas_pos)
        elif self.state.current_mode == EditorMode.ADD_CONTINENT_TERRITORY:
            return self._try_add_territory_to_continent(canvas_pos)
        elif self.state.current_mode == EditorMode.REMOVE_CONTINENT_TERRITORY:
            return self._try_remove_territory_from_continent(canvas_pos)
        
        return False
    
    def _try_add_territory(self, pos: Tuple[int, int]) -> bool:
        """Try to add a territory at the given position."""
        # Check if position is in bounds
        if not is_position_in_bounds(pos, self.screen_width, self.screen_height):
            print("Position is outside screen bounds")
            return False
        
        # Check collision with existing territories
        existing_territories = self.state.working_map.get_all_territories()
        if territories_collide(pos, existing_territories, self.collision_radius):
            print("Position collides with existing territory")
            return False
        
        # Create new territory
        territory_id = self.state.generate_territory_id()
        territory_name = self.state.generate_territory_name(territory_id)
        
        territory = Territory(
            id=territory_id,
            name=territory_name,
            x=pos[0],
            y=pos[1]
        )
        
        self.state.working_map.add_territory(territory)
        print(f"Added territory {territory_name} at ({pos[0]}, {pos[1]})")
        return True
    
    def _try_remove_territory(self, pos: Tuple[int, int]) -> bool:
        """Try to remove a territory at the given position."""
        territory = get_territory_at_position(pos, 
                                            self.state.working_map.get_all_territories(),
                                            self.territory_radius)
        
        if not territory:
            print("No territory found at position")
            return False
        
        # Remove territory and all its connections
        territory_id = territory.id
        territory_name = territory.name
        
        # Remove from all continents first
        for continent in self.state.working_map.get_all_continents():
            if territory_id in continent.territory_ids:
                continent.territory_ids.remove(territory_id)
        
        # Remove all connections
        connected_territories = self.state.working_map.get_connected_territories(territory_id)
        for connected_id in list(connected_territories):  # Create a list copy to avoid set modification during iteration
            self.state.working_map.remove_connection(territory_id, connected_id)
        
        # Remove territory
        self.state.working_map.remove_territory(territory_id)
        
        print(f"Removed territory {territory_name}")
        return True
    
    def _handle_edge_click(self, pos: Tuple[int, int]) -> bool:
        """Handle edge creation clicks (two-step process)."""
        territory = get_territory_at_position(pos,
                                            self.state.working_map.get_all_territories(),
                                            self.territory_radius)
        
        if not territory:
            print("No territory found at position")
            return False
        
        if not self.state.selected_territory_for_edge:
            # Step 1: Select start territory
            self.state.selected_territory_for_edge = territory.id
            print(f"Selected start territory: {territory.name}")
            return True
        else:
            # Step 2: Select end territory and create edge
            start_territory = self.state.working_map.get_territory(
                self.state.selected_territory_for_edge)
            
            if not start_territory:
                print("Start territory not found")
                self.state.selected_territory_for_edge = None
                return False
            
            # Validate edge creation
            is_valid, message = validate_edge_creation(start_territory, territory,
                                                     self.state.working_map.get_all_territories(),
                                                     self.state.working_map)
            
            if is_valid:
                # Create edge
                self.state.working_map.add_connection(start_territory.id, territory.id)
                print(f"Created edge between {start_territory.name} and {territory.name}")
            else:
                print(f"Cannot create edge: {message}")
            
            # Reset selection
            self.state.selected_territory_for_edge = None
            return is_valid
    
    def _try_rename_territory(self, pos: Tuple[int, int]) -> bool:
        """Try to rename a territory at the given position."""
        territory = get_territory_at_position(pos,
                                            self.state.working_map.get_all_territories(),
                                            self.territory_radius)
        
        if not territory:
            print("No territory found at position")
            return False
        
        # Set territory for renaming (will be handled by UI)
        self.state.renaming_territory = territory.id
        print(f"Selected territory for renaming: {territory.name}")
        return True
    
    def _try_add_territory_to_continent(self, pos: Tuple[int, int]) -> bool:
        """Try to add a territory to the current continent."""
        territory = get_territory_at_position(pos,
                                            self.state.working_map.get_all_territories(),
                                            self.territory_radius)
        
        if not territory:
            print("No territory found at position")
            return False
        
        # Get the continent ID for the current continent index
        continent_id = self.state.generate_continent_id()
        continent = self.state.working_map.get_continent(continent_id)
        
        if not continent:
            # Create new continent with this territory
            continent = self.state.working_map.create_continent(
                continent_id,
                self.state.generate_continent_name(),
                self.state.get_current_continent_color(),
                territory.id
            )
            print(f"Created {continent.name} with {territory.name}")
            return True
        else:
            # Add territory to existing continent
            if territory.id not in continent.territory_ids:
                continent.territory_ids.append(territory.id)
                # Update territory-to-continent mapping
                self.state.working_map.territory_to_continent[territory.id] = continent.id
                print(f"Added {territory.name} to {continent.name}")
                return True
            else:
                print(f"{territory.name} is already in {continent.name}")
                return False
    
    def _try_remove_territory_from_continent(self, pos: Tuple[int, int]) -> bool:
        """Try to remove a territory from the current continent."""
        territory = get_territory_at_position(pos,
                                            self.state.working_map.get_all_territories(),
                                            self.territory_radius)
        
        if not territory:
            print("No territory found at position")
            return False
        
        # Find continent containing this territory
        continent = self.state.working_map.get_continent_for_territory(territory.id)
        
        if not continent:
            print(f"{territory.name} is not in any continent")
            return False
        
        # Remove territory from continent
        if territory.id in continent.territory_ids:
            continent.territory_ids.remove(territory.id)
            # Update territory-to-continent mapping
            if territory.id in self.state.working_map.territory_to_continent:
                del self.state.working_map.territory_to_continent[territory.id]
            print(f"Removed {territory.name} from {continent.name}")
            return True
        else:
            print(f"{territory.name} is not in {continent.name}")
            return False
    
    def handle_keyboard_shortcut(self, key: int) -> Optional[str]:
        """Handle keyboard shortcuts. Returns action string or None."""
        if key == pygame.K_ESCAPE:
            # Cancel current operation
            if self.state.current_mode == EditorMode.ADD_EDGE:
                self.state.selected_territory_for_edge = None
                print("Cancelled edge creation")
            elif self.state.current_mode == EditorMode.RENAME_TERRITORY:
                self.state.renaming_territory = None
                print("Cancelled territory renaming")
            return "cancel"
        
        elif key == pygame.K_DELETE:
            # Delete selected territory (if any)
            if self.state.selected_territory_for_edge:
                territory = self.state.working_map.get_territory(
                    self.state.selected_territory_for_edge)
                if territory:
                    self._try_remove_territory((territory.x, territory.y))
                self.state.selected_territory_for_edge = None
                return "delete"
        
        elif pygame.K_1 <= key <= pygame.K_6:
            # Select mode by number (1-6)
            mode_index = key - pygame.K_1
            modes = list(EditorMode)
            if 0 <= mode_index < len(modes):
                self.state.set_mode(modes[mode_index])
                print(f"Switched to mode: {modes[mode_index].value}")
                return f"mode_{modes[mode_index].value}"
        
        elif key == pygame.K_PLUS or key == pygame.K_EQUALS:
            # Next continent
            self.state.next_continent()
            print(f"Switched to continent {self.state.current_continent_index + 1}")
            return "continent_plus"
        
        elif key == pygame.K_MINUS:
            # Previous continent
            self.state.previous_continent()
            print(f"Switched to continent {self.state.current_continent_index + 1}")
            return "continent_minus"
        
        return None
