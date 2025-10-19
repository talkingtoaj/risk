"""
Map editor state management and enums.
"""
from typing import Optional, List, Tuple
from enum import Enum
from dataclasses import dataclass
from .map import Map


class EditorMode(Enum):
    """Available editor modes."""
    ADD_TERRITORY = "add_territory"
    REMOVE_TERRITORY = "remove_territory"
    ADD_EDGE = "add_edge"
    RENAME_TERRITORY = "rename_territory"
    ADD_CONTINENT_TERRITORY = "add_continent_territory"
    REMOVE_CONTINENT_TERRITORY = "remove_continent_territory"


@dataclass
class MapEditorState:
    """State management for the map editor."""
    
    def __init__(self):
        self.current_mode: EditorMode = EditorMode.ADD_TERRITORY
        self.selected_territory_for_edge: Optional[str] = None
        self.renaming_territory: Optional[str] = None
        self.current_continent_index: int = 0
        self.working_map: Map = Map()
        self.next_territory_id: int = 1
        
        # Predefined continent colors (10 colors)
        self.continent_colors: List[Tuple[int, int, int]] = [
            (255, 100, 100),  # Red
            (100, 255, 100),  # Green
            (100, 100, 255),  # Blue
            (255, 255, 100),  # Yellow
            (255, 100, 255),  # Magenta
            (100, 255, 255),  # Cyan
            (255, 150, 100),  # Orange
            (150, 100, 255),  # Purple
            (100, 255, 150),  # Light Green
            (255, 200, 100),  # Light Orange
        ]
    
    def set_mode(self, mode: EditorMode) -> None:
        """Set the current editor mode."""
        self.current_mode = mode
        # Reset state when changing modes
        if mode != EditorMode.ADD_EDGE:
            self.selected_territory_for_edge = None
        if mode != EditorMode.RENAME_TERRITORY:
            self.renaming_territory = None
    
    def get_current_continent_color(self) -> Tuple[int, int, int]:
        """Get the color for the current continent."""
        return self.continent_colors[self.current_continent_index]
    
    def next_continent(self) -> None:
        """Move to the next continent."""
        self.current_continent_index = (self.current_continent_index + 1) % len(self.continent_colors)
    
    def previous_continent(self) -> None:
        """Move to the previous continent."""
        self.current_continent_index = (self.current_continent_index - 1) % len(self.continent_colors)
    
    def generate_territory_id(self) -> str:
        """Generate the next territory ID."""
        territory_id = f"T{self.next_territory_id}"
        self.next_territory_id += 1
        return territory_id
    
    def generate_territory_name(self, territory_id: str) -> str:
        """Generate a territory name from ID."""
        return territory_id
    
    def generate_continent_id(self) -> str:
        """Generate a continent ID."""
        return f"C{self.current_continent_index + 1}"
    
    def generate_continent_name(self) -> str:
        """Generate a continent name."""
        return f"Continent {self.current_continent_index + 1}"
