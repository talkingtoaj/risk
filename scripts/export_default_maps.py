#!/usr/bin/env python3
"""
Script to export default maps as JSON files.
"""
import sys
import os
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from game.map import Map, MapType
from game.map_serializer import MapSerializer


def export_default_maps():
    """Export all default maps to JSON files."""
    serializer = MapSerializer()
    scenarios_dir = project_root / "scenarios"
    
    # Ensure scenarios directory exists
    scenarios_dir.mkdir(exist_ok=True)
    
    print("Exporting default maps...")
    
    for map_type in MapType:
        print(f"Exporting {map_type.value} map...")
        
        # Create map
        map_obj = Map()
        map_obj.create_map(map_type)
        
        # Export to JSON
        filename = f"default_{map_type.value}.json"
        success = serializer.save_map(map_obj, filename, str(scenarios_dir))
        
        if success:
            print(f"  ✓ Saved as {filename}")
        else:
            print(f"  ✗ Failed to save {filename}")
    
    print("\nExport complete!")
    
    # List all files in scenarios directory
    print("\nFiles in scenarios directory:")
    for file_path in sorted(scenarios_dir.glob("*.json")):
        print(f"  - {file_path.name}")


if __name__ == "__main__":
    export_default_maps()
