"""
Map system using graph representation for territories and connections.
"""
from typing import Dict, List, Set, Optional
from dataclasses import dataclass
from enum import Enum
from .continent import Continent


class MapType(Enum):
    """Different types of maps available."""
    SIMPLE_RING = "simple_ring"
    CROSS_PATTERN = "cross_pattern"
    COMPLEX_NETWORK = "complex_network"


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
        self.continents: Dict[str, Continent] = {}
        self.territory_to_continent: Dict[str, str] = {}  # territory_id -> continent_id
    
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
    
    def create_map(self, map_type: MapType) -> None:
        """Create a map based on the specified type."""
        # Clear existing data
        self.territories.clear()
        self.connections.clear()
        self.continents.clear()
        self.territory_to_continent.clear()
        
        if map_type == MapType.SIMPLE_RING:
            self.create_simple_ring()
        elif map_type == MapType.CROSS_PATTERN:
            self.create_cross_pattern()
        elif map_type == MapType.COMPLEX_NETWORK:
            self.create_complex_network()
        else:
            raise ValueError(f"Unknown map type: {map_type}")
        
        # Set up continents for the map type
        self._setup_continents(map_type)
    
    def create_simple_ring(self) -> None:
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
    
    def create_cross_pattern(self) -> None:
        """Create a cross pattern map with 9 territories."""
        # Add territories in cross pattern
        territories_data = [
            ("A", "North", 400, 100),
            ("B", "Northeast", 500, 200),
            ("C", "East", 600, 300),
            ("D", "Southeast", 500, 400),
            ("E", "South", 400, 500),
            ("F", "Southwest", 300, 400),
            ("G", "West", 200, 300),
            ("H", "Northwest", 300, 200),
            ("I", "Center", 400, 300),
        ]
        
        for territory_id, name, x, y in territories_data:
            territory = Territory(id=territory_id, name=name, x=x, y=y)
            self.add_territory(territory)
        
        # Add connections in cross pattern (center connects to all)
        connections = [
            ("I", "A"), ("I", "B"), ("I", "C"), ("I", "D"),
            ("I", "E"), ("I", "F"), ("I", "G"), ("I", "H"),
            ("A", "B"), ("B", "C"), ("C", "D"), ("D", "E"),
            ("E", "F"), ("F", "G"), ("G", "H"), ("H", "A")
        ]
        
        for territory1, territory2 in connections:
            self.add_connection(territory1, territory2)
    
    def create_complex_network(self) -> None:
        """Create a complex network map with 12 territories."""
        # Add territories in a more complex pattern
        territories_data = [
            ("A", "Alpha", 200, 150),
            ("B", "Beta", 400, 100),
            ("C", "Gamma", 600, 150),
            ("D", "Delta", 700, 300),
            ("E", "Epsilon", 600, 450),
            ("F", "Zeta", 400, 500),
            ("G", "Eta", 200, 450),
            ("H", "Theta", 100, 300),
            ("I", "Iota", 300, 250),
            ("J", "Kappa", 500, 250),
            ("K", "Lambda", 500, 350),
            ("L", "Mu", 300, 350),
        ]
        
        for territory_id, name, x, y in territories_data:
            territory = Territory(id=territory_id, name=name, x=x, y=y)
            self.add_territory(territory)
        
        # Add connections creating a complex network
        connections = [
            # Outer ring
            ("A", "B"), ("B", "C"), ("C", "D"), ("D", "E"),
            ("E", "F"), ("F", "G"), ("G", "H"), ("H", "A"),
            # Inner connections
            ("A", "I"), ("B", "I"), ("B", "J"), ("C", "J"),
            ("C", "K"), ("D", "K"), ("E", "K"), ("E", "L"),
            ("F", "L"), ("G", "L"), ("G", "I"), ("H", "I"),
            # Cross connections
            ("I", "J"), ("J", "K"), ("K", "L"), ("L", "I")
        ]
        
        for territory1, territory2 in connections:
            self.add_connection(territory1, territory2)
    
    def create_simple_map(self) -> None:
        """Legacy method for backward compatibility."""
        self.create_simple_ring()
    
    # Continent-related methods
    def add_continent(self, continent: Continent) -> None:
        """Add a continent to the map."""
        self.continents[continent.id] = continent
        for territory_id in continent.territory_ids:
            self.territory_to_continent[territory_id] = continent.id
    
    def get_continent(self, continent_id: str) -> Optional[Continent]:
        """Get a continent by its ID."""
        return self.continents.get(continent_id)
    
    def get_continent_for_territory(self, territory_id: str) -> Optional[Continent]:
        """Get the continent that contains the given territory."""
        continent_id = self.territory_to_continent.get(territory_id)
        if continent_id:
            return self.get_continent(continent_id)
        return None
    
    def get_continents_by_owner(self, player_id: str) -> List[Continent]:
        """Get all continents fully controlled by a player."""
        controlled_continents = []
        for continent in self.continents.values():
            if self.is_continent_fully_controlled(continent.id, player_id):
                controlled_continents.append(continent)
        return controlled_continents
    
    def is_continent_fully_controlled(self, continent_id: str, player_id: str) -> bool:
        """Check if a player fully controls a continent."""
        continent = self.get_continent(continent_id)
        if not continent:
            return False
        
        for territory_id in continent.territory_ids:
            territory = self.get_territory(territory_id)
            if not territory or territory.owner != player_id:
                return False
        
        return True
    
    def get_continent_control_percentage(self, continent_id: str, player_id: str) -> float:
        """Get the percentage of a continent controlled by a player."""
        continent = self.get_continent(continent_id)
        if not continent:
            return 0.0
        
        controlled_count = 0
        for territory_id in continent.territory_ids:
            territory = self.get_territory(territory_id)
            if territory and territory.owner == player_id:
                controlled_count += 1
        
        return controlled_count / len(continent.territory_ids)
    
    def get_all_continents(self) -> List[Continent]:
        """Get all continents on the map."""
        return list(self.continents.values())
    
    def remove_territory(self, territory_id: str) -> None:
        """Remove a territory from the map."""
        if territory_id in self.territories:
            # Remove from connections
            if territory_id in self.connections:
                # Remove connections to this territory from other territories
                for connected_id in self.connections[territory_id]:
                    if connected_id in self.connections:
                        self.connections[connected_id].discard(territory_id)
                del self.connections[territory_id]
            
            # Remove from continents
            if territory_id in self.territory_to_continent:
                continent_id = self.territory_to_continent[territory_id]
                continent = self.get_continent(continent_id)
                if continent and territory_id in continent.territory_ids:
                    continent.territory_ids.remove(territory_id)
                del self.territory_to_continent[territory_id]
            
            # Remove territory
            del self.territories[territory_id]
    
    def remove_connection(self, territory1_id: str, territory2_id: str) -> None:
        """Remove a connection between two territories."""
        if territory1_id in self.connections:
            self.connections[territory1_id].discard(territory2_id)
        if territory2_id in self.connections:
            self.connections[territory2_id].discard(territory1_id)
    
    def create_continent(self, continent_id: str, name: str, color: tuple, territory_id: str = None) -> Continent:
        """Create a new continent."""
        territory_ids = [territory_id] if territory_id else []
        continent = Continent(
            id=continent_id,
            name=name,
            territory_ids=territory_ids,
            bonus_armies=2,  # Default bonus
            color=color,
            strategic_value=1.0  # Default strategic value
        )
        self.add_continent(continent)
        return continent
    
    def _setup_continents(self, map_type: MapType) -> None:
        """Set up continents for the specified map type."""
        if map_type == MapType.SIMPLE_RING:
            # North America: A, B, C (3 territories, +2 bonus, strategic_value: 0.6)
            north_america = Continent(
                id="north_america",
                name="North America",
                territory_ids=["A", "B", "C"],
                bonus_armies=2,
                color=(100, 150, 200),  # Blue
                strategic_value=0.6
            )
            self.add_continent(north_america)
            
            # Europe: D, E, F (3 territories, +2 bonus, strategic_value: 0.6)
            europe = Continent(
                id="europe",
                name="Europe",
                territory_ids=["D", "E", "F"],
                bonus_armies=2,
                color=(200, 100, 100),  # Red
                strategic_value=0.6
            )
            self.add_continent(europe)
            
        elif map_type == MapType.CROSS_PATTERN:
            # Asia: Center + 4 surrounding (5 territories, +3 bonus, strategic_value: 0.8)
            asia = Continent(
                id="asia",
                name="Asia",
                territory_ids=["I", "A", "B", "C", "D"],  # Center + 4 directions
                bonus_armies=3,
                color=(150, 200, 100),  # Green
                strategic_value=0.8
            )
            self.add_continent(asia)
            
            # Africa: 4 corner territories (4 territories, +2 bonus, strategic_value: 0.4)
            africa = Continent(
                id="africa",
                name="Africa",
                territory_ids=["E", "F", "G", "H"],  # 4 corners
                bonus_armies=2,
                color=(200, 150, 50),  # Orange
                strategic_value=0.4
            )
            self.add_continent(africa)
            
        elif map_type == MapType.COMPLEX_NETWORK:
            # North: 4 territories (+2 bonus, strategic_value: 0.5)
            north = Continent(
                id="north",
                name="North",
                territory_ids=["A", "B", "C", "H"],
                bonus_armies=2,
                color=(100, 200, 200),  # Cyan
                strategic_value=0.5
            )
            self.add_continent(north)
            
            # South: 4 territories (+2 bonus, strategic_value: 0.5)
            south = Continent(
                id="south",
                name="South",
                territory_ids=["E", "F", "G", "L"],
                bonus_armies=2,
                color=(200, 100, 200),  # Magenta
                strategic_value=0.5
            )
            self.add_continent(south)
            
            # East: 4 territories (+2 bonus, strategic_value: 0.5)
            east = Continent(
                id="east",
                name="East",
                territory_ids=["C", "D", "E", "K"],
                bonus_armies=2,
                color=(200, 200, 100),  # Yellow
                strategic_value=0.5
            )
            self.add_continent(east)
            
            # West: 4 territories (+2 bonus, strategic_value: 0.5)
            west = Continent(
                id="west",
                name="West",
                territory_ids=["A", "G", "H", "I"],
                bonus_armies=2,
                color=(150, 100, 200),  # Purple
                strategic_value=0.5
            )
            self.add_continent(west)
