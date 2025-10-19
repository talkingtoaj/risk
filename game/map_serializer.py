"""
Map serialization for saving and loading maps as JSON.
"""
import json
from typing import Dict, List, Any
from pathlib import Path
from .map import Map, Territory, Continent


class MapSerializer:
    """Handles serialization and deserialization of maps to/from JSON."""
    
    @staticmethod
    def serialize_map(map_obj: Map) -> Dict[str, Any]:
        """Convert Map to JSON-serializable dict."""
        territories_data = []
        for territory in map_obj.get_all_territories():
            territories_data.append({
                "id": territory.id,
                "name": territory.name,
                "x": territory.x,
                "y": territory.y
            })
        
        # Get connections
        connections_data = []
        for territory in map_obj.get_all_territories():
            for connected_id in map_obj.get_connected_territories(territory.id):
                # Avoid duplicate connections by only adding if territory.id < connected_id
                if territory.id < connected_id:
                    connections_data.append([territory.id, connected_id])
        
        # Get continents (only those with territories)
        continents_data = []
        for continent in map_obj.get_all_continents():
            # Only include continents that have territories
            if continent.territory_ids:
                continents_data.append({
                    "id": continent.id,
                    "name": continent.name,
                    "territory_ids": continent.territory_ids,
                    "bonus_armies": continent.bonus_armies,
                    "color": list(continent.color),  # Convert tuple to list for JSON
                    "strategic_value": continent.strategic_value
                })
        
        return {
            "territories": territories_data,
            "connections": connections_data,
            "continents": continents_data
        }
    
    @staticmethod
    def deserialize_map(data: Dict[str, Any]) -> Map:
        """Create Map from JSON dict."""
        map_obj = Map()
        
        # Create territories
        territories = {}
        for territory_data in data.get("territories", []):
            territory = Territory(
                id=territory_data["id"],
                name=territory_data["name"],
                x=territory_data["x"],
                y=territory_data["y"]
            )
            territories[territory.id] = territory
            map_obj.add_territory(territory)
        
        # Create connections
        for connection in data.get("connections", []):
            if len(connection) == 2:
                map_obj.add_connection(connection[0], connection[1])
        
        # Create continents
        for continent_data in data.get("continents", []):
            continent = Continent(
                id=continent_data["id"],
                name=continent_data["name"],
                territory_ids=continent_data["territory_ids"],
                bonus_armies=continent_data["bonus_armies"],
                color=tuple(continent_data["color"]),  # Convert list back to tuple
                strategic_value=continent_data["strategic_value"]
            )
            map_obj.add_continent(continent)
        
        return map_obj
    
    @staticmethod
    def save_map(map_obj: Map, filename: str, scenarios_dir: str = "scenarios") -> bool:
        """Save map to JSON file in scenarios directory."""
        try:
            scenarios_path = Path(scenarios_dir)
            scenarios_path.mkdir(exist_ok=True)
            
            # Ensure filename has .json extension
            if not filename.endswith('.json'):
                filename += '.json'
            
            file_path = scenarios_path / filename
            
            # Clean up empty continents before saving
            empty_continents = []
            for continent in map_obj.get_all_continents():
                if not continent.territory_ids:
                    empty_continents.append(continent.id)
            
            if empty_continents:
                print(f"Removing empty continents before saving: {empty_continents}")
            
            data = MapSerializer.serialize_map(map_obj)
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=2)
            
            print(f"Map saved successfully as {filename}")
            return True
        except Exception as e:
            print(f"Error saving map: {e}")
            return False
    
    @staticmethod
    def load_map(filename: str, scenarios_dir: str = "scenarios") -> Map:
        """Load map from JSON file in scenarios directory."""
        try:
            # Ensure filename has .json extension
            if not filename.endswith('.json'):
                filename += '.json'
            
            file_path = Path(scenarios_dir) / filename
            
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            return MapSerializer.deserialize_map(data)
        except Exception as e:
            print(f"Error loading map: {e}")
            return Map()
    
    @staticmethod
    def list_available_maps(scenarios_dir: str = "scenarios") -> List[str]:
        """List all available map files in scenarios directory."""
        try:
            scenarios_path = Path(scenarios_dir)
            if not scenarios_path.exists():
                return []
            
            map_files = []
            for file_path in scenarios_path.glob("*.json"):
                map_files.append(file_path.stem)  # filename without extension
            
            return sorted(map_files)
        except Exception as e:
            print(f"Error listing maps: {e}")
            return []
