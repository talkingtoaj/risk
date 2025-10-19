"""
Collision detection utilities for the map editor.
"""
import math
from typing import List, Tuple, Set, Optional
from game.map import Territory


def territories_collide(pos: Tuple[int, int], territories: List[Territory], 
                       collision_radius: float = 45.0) -> bool:
    """Check if position collides with any territory."""
    x, y = pos
    
    for territory in territories:
        # Calculate distance from position to territory center
        distance = math.sqrt((x - territory.x) ** 2 + (y - territory.y) ** 2)
        if distance <= collision_radius:
            return True
    
    return False


def line_intersects_territories(start_pos: Tuple[int, int], end_pos: Tuple[int, int], 
                               territories: List[Territory], exclude_ids: Set[str],
                               territory_radius: float = 30.0) -> bool:
    """Check if line segment intersects any territory."""
    for territory in territories:
        if territory.id in exclude_ids:
            continue
        
        if _line_intersects_circle(start_pos, end_pos, 
                                 (territory.x, territory.y), territory_radius):
            return True
    
    return False


def _line_intersects_circle(line_start: Tuple[int, int], line_end: Tuple[int, int],
                           circle_center: Tuple[int, int], circle_radius: float) -> bool:
    """Check if a line segment intersects a circle."""
    x1, y1 = line_start
    x2, y2 = line_end
    cx, cy = circle_center
    
    # Calculate distance from circle center to line segment
    distance = _point_to_line_distance(cx, cy, x1, y1, x2, y2)
    
    return distance <= circle_radius


def _point_to_line_distance(px: int, py: int, x1: int, y1: int, x2: int, y2: int) -> float:
    """Calculate the distance from a point to a line segment."""
    # Vector from line start to end
    line_dx = x2 - x1
    line_dy = y2 - y1
    
    # Vector from line start to point
    point_dx = px - x1
    point_dy = py - y1
    
    # Calculate the projection parameter
    line_length_squared = line_dx * line_dx + line_dy * line_dy
    
    if line_length_squared == 0:
        # Line is actually a point
        return math.sqrt(point_dx * point_dx + point_dy * point_dy)
    
    # Calculate projection parameter (0 to 1 means on the line segment)
    projection = (point_dx * line_dx + point_dy * line_dy) / line_length_squared
    
    # Clamp projection to line segment
    projection = max(0, min(1, projection))
    
    # Find closest point on line segment
    closest_x = x1 + projection * line_dx
    closest_y = y1 + projection * line_dy
    
    # Calculate distance from point to closest point on line
    distance_x = px - closest_x
    distance_y = py - closest_y
    
    return math.sqrt(distance_x * distance_x + distance_y * distance_y)


def get_territory_at_position(pos: Tuple[int, int], territories: List[Territory],
                             territory_radius: float = 30.0) -> Optional[Territory]:
    """Get territory at the given screen position."""
    x, y = pos
    
    for territory in territories:
        # Calculate distance from click to territory center
        distance = math.sqrt((x - territory.x) ** 2 + (y - territory.y) ** 2)
        if distance <= territory_radius:
            return territory
    
    return None


def validate_edge_creation(start_territory: Territory, end_territory: Territory,
                          all_territories: List[Territory], map_obj) -> Tuple[bool, str]:
    """Validate if an edge can be created between two territories."""
    # Check: not same territory
    if start_territory.id == end_territory.id:
        return False, "Cannot connect territory to itself"
    
    # Check: edge doesn't exist already
    if map_obj.are_connected(start_territory.id, end_territory.id):
        return False, "Edge already exists"
    
    # Check: line doesn't pass through another territory's radius
    exclude_ids = {start_territory.id, end_territory.id}
    if line_intersects_territories((start_territory.x, start_territory.y),
                                 (end_territory.x, end_territory.y),
                                 all_territories, exclude_ids):
        return False, "Edge would pass through another territory"
    
    return True, "Valid edge"


def is_position_in_bounds(pos: Tuple[int, int], screen_width: int = 1000, 
                         screen_height: int = 800, margin: int = 50) -> bool:
    """Check if position is within screen bounds with margin."""
    x, y = pos
    return (margin <= x <= screen_width - margin and 
            margin <= y <= screen_height - margin)
