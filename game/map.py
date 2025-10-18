"""
Map system using graph representation for territories and connections.
"""
from typing import Dict, List, Set, Optional
from dataclasses import dataclass


@dataclass
class Territory:
    """Represents a territory on the map."""
    id: str
    name: str
    x: int  # Position for rendering
    y: int  # Position for rendering
    armies: int = 0
    owner: Optional[str] = None  # Player ID who owns this territory


class Map:
    """Graph-based map system for the battle game."""
    
    def __init__(self):
        self.territories: Dict[str, Territory] = {}
        self.connections: Dict[str, Set[str]] = {}  # territory_id -> set of connected territory_ids
    
    def add_territory(self, territory: Territory) -> None:
        """Add a territory to the map."""
        self.territories[territory.id] = territory
        if territory.id not in self.connections:
            self.connections[territory.id] = set()
    
    def add_connection(self, territory1_id: str, territory2_id: str) -> None:
        """Add a bidirectional connection between two territories."""
        if territory1_id not in self.territories or territory2_id not in self.territories:
            raise ValueError("Both territories must exist before adding connection")
        
        self.connections[territory1_id].add(territory2_id)
        self.connections[territory2_id].add(territory1_id)
    
    def get_connected_territories(self, territory_id: str) -> Set[str]:
        """Get all territories connected to the given territory."""
        return self.connections.get(territory_id, set())
    
    def are_connected(self, territory1_id: str, territory2_id: str) -> bool:
        """Check if two territories are directly connected."""
        return territory2_id in self.connections.get(territory1_id, set())
    
    def get_territory(self, territory_id: str) -> Optional[Territory]:
        """Get a territory by its ID."""
        return self.territories.get(territory_id)
    
    def get_all_territories(self) -> List[Territory]:
        """Get all territories on the map."""
        return list(self.territories.values())
    
    def get_territories_by_owner(self, owner_id: str) -> List[Territory]:
        """Get all territories owned by a specific player."""
        return [t for t in self.territories.values() if t.owner == owner_id]
    
    def set_territory_owner(self, territory_id: str, owner_id: str) -> None:
        """Set the owner of a territory."""
        if territory_id in self.territories:
            self.territories[territory_id].owner = owner_id
    
    def set_territory_armies(self, territory_id: str, armies: int) -> None:
        """Set the number of armies in a territory."""
        if territory_id in self.territories:
            self.territories[territory_id].armies = armies
    
    def create_simple_map(self) -> None:
        """Create a simple test map with 6 territories in a ring."""
        # Add territories
        territories_data = [
            ("A", "North", 300, 100),
            ("B", "Northeast", 500, 200),
            ("C", "Southeast", 500, 400),
            ("D", "South", 300, 500),
            ("E", "Southwest", 100, 400),
            ("F", "Northwest", 100, 200),
        ]
        
        for territory_id, name, x, y in territories_data:
            territory = Territory(id=territory_id, name=name, x=x, y=y)
            self.add_territory(territory)
        
        # Add connections in a ring
        connections = [
            ("A", "B"), ("B", "C"), ("C", "D"),
            ("D", "E"), ("E", "F"), ("F", "A")
        ]
        
        for territory1, territory2 in connections:
            self.add_connection(territory1, territory2)
