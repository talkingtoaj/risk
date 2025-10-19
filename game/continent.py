"""
Continent system for the battle game.
"""
from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class Continent:
    """Represents a continent on the map."""
    id: str
    name: str
    territory_ids: List[str]
    bonus_armies: int
    color: Tuple[int, int, int]
    strategic_value: float
    
    def __post_init__(self):
        """Validate continent data after initialization."""
        # Allow empty continents for map editor (territories can be added/removed)
        # if not self.territory_ids:
        #     raise ValueError(f"Continent {self.id} must have at least one territory")
        if self.bonus_armies < 0:
            raise ValueError(f"Continent {self.id} bonus armies must be non-negative")
        if not (0.0 <= self.strategic_value <= 1.0):
            raise ValueError(f"Continent {self.id} strategic value must be between 0.0 and 1.0")
        if len(self.color) != 3 or not all(0 <= c <= 255 for c in self.color):
            raise ValueError(f"Continent {self.id} color must be RGB tuple with values 0-255")
