"""
Map validation utilities for ensuring maps are playable.
"""
from typing import List, Tuple, Set
from game.map import Map, Territory, Continent


class MapValidator:
    """Validates maps to ensure they are playable."""
    
    @staticmethod
    def validate_map(map_obj: Map) -> Tuple[bool, List[str]]:
        """Validate a map. Returns (is_valid, list_of_errors)."""
        errors = []
        
        # Get all territories
        territories = map_obj.get_all_territories()
        
        # Must have at least 4 territories
        if len(territories) < 4:
            errors.append(f"Map must have at least 4 territories, found {len(territories)}")
        
        # Check territory validity
        territory_ids = set()
        for territory in territories:
            # Check for duplicate IDs
            if territory.id in territory_ids:
                errors.append(f"Duplicate territory ID: {territory.id}")
            territory_ids.add(territory.id)
            
            # Check territory has name
            if not territory.name or territory.name.strip() == "":
                errors.append(f"Territory {territory.id} has no name")
            
            # Check territory is in screen bounds
            if not MapValidator._is_position_in_bounds(territory.x, territory.y):
                errors.append(f"Territory {territory.id} is outside screen bounds")
        
        # Check graph connectivity
        if not MapValidator._is_graph_connected(map_obj, territories):
            errors.append("Map is not fully connected - some territories are unreachable")
        
        # Check continents
        continents = map_obj.get_all_continents()
        for continent in continents:
            # Check continent has valid territories
            for territory_id in continent.territory_ids:
                if territory_id not in territory_ids:
                    errors.append(f"Continent {continent.id} references non-existent territory {territory_id}")
            
            # Check continent has territories
            if len(continent.territory_ids) == 0:
                errors.append(f"Continent {continent.id} has no territories")
            
            # Check continent has valid bonus
            if continent.bonus_armies < 0:
                errors.append(f"Continent {continent.id} has negative bonus armies")
        
        # Check for isolated territories (territories with no connections)
        for territory in territories:
            connections = map_obj.get_connections(territory.id)
            if len(connections) == 0:
                errors.append(f"Territory {territory.id} has no connections")
        
        # Check for duplicate connections
        all_connections = set()
        for territory in territories:
            connections = map_obj.get_connections(territory.id)
            for connected_id in connections:
                # Create normalized connection (smaller ID first)
                connection = tuple(sorted([territory.id, connected_id]))
                if connection in all_connections:
                    errors.append(f"Duplicate connection between {territory.id} and {connected_id}")
                all_connections.add(connection)
        
        return len(errors) == 0, errors
    
    @staticmethod
    def _is_position_in_bounds(x: int, y: int, screen_width: int = 1000, 
                              screen_height: int = 800, margin: int = 50) -> bool:
        """Check if position is within screen bounds with margin."""
        return (margin <= x <= screen_width - margin and 
                margin <= y <= screen_height - margin)
    
    @staticmethod
    def _is_graph_connected(map_obj: Map, territories: List[Territory]) -> bool:
        """Check if the map graph is fully connected using BFS."""
        if not territories:
            return True
        
        # Start BFS from first territory
        start_territory = territories[0]
        visited = set()
        queue = [start_territory.id]
        visited.add(start_territory.id)
        
        while queue:
            current_id = queue.pop(0)
            connections = map_obj.get_connections(current_id)
            
            for connected_id in connections:
                if connected_id not in visited:
                    visited.add(connected_id)
                    queue.append(connected_id)
        
        # Check if all territories were visited
        return len(visited) == len(territories)
    
    @staticmethod
    def get_map_statistics(map_obj: Map) -> dict:
        """Get statistics about the map."""
        territories = map_obj.get_all_territories()
        continents = map_obj.get_all_continents()
        
        # Count connections
        total_connections = 0
        for territory in territories:
            total_connections += len(map_obj.get_connections(territory.id))
        total_connections //= 2  # Each connection counted twice
        
        # Calculate average connections per territory
        avg_connections = total_connections / len(territories) if territories else 0
        
        # Find territories with most/least connections
        territory_connection_counts = []
        for territory in territories:
            count = len(map_obj.get_connections(territory.id))
            territory_connection_counts.append((territory.id, count))
        
        territory_connection_counts.sort(key=lambda x: x[1])
        min_connections = territory_connection_counts[0][1] if territory_connection_counts else 0
        max_connections = territory_connection_counts[-1][1] if territory_connection_counts else 0
        
        return {
            "territory_count": len(territories),
            "continent_count": len(continents),
            "total_connections": total_connections,
            "average_connections_per_territory": round(avg_connections, 2),
            "min_connections": min_connections,
            "max_connections": max_connections,
            "is_connected": MapValidator._is_graph_connected(map_obj, territories)
        }
    
    @staticmethod
    def suggest_improvements(map_obj: Map) -> List[str]:
        """Suggest improvements for the map."""
        suggestions = []
        territories = map_obj.get_all_territories()
        
        if len(territories) < 6:
            suggestions.append("Consider adding more territories for better gameplay (6+ recommended)")
        
        # Check for territories with too few connections
        for territory in territories:
            connections = map_obj.get_connections(territory.id)
            if len(connections) < 2:
                suggestions.append(f"Territory {territory.id} has only {len(connections)} connection(s) - consider adding more")
        
        # Check for territories with too many connections
        for territory in territories:
            connections = map_obj.get_connections(territory.id)
            if len(connections) > 6:
                suggestions.append(f"Territory {territory.id} has {len(connections)} connections - consider reducing for balance")
        
        # Check continent balance
        continents = map_obj.get_all_continents()
        if continents:
            continent_sizes = [len(c.territory_ids) for c in continents]
            min_size = min(continent_sizes)
            max_size = max(continent_sizes)
            
            if max_size - min_size > 3:
                suggestions.append("Continent sizes are unbalanced - consider redistributing territories")
        
        return suggestions
