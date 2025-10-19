"""
Specific animation implementations for the battle game.
"""
import pygame
from typing import Tuple, List
from .animation_manager import Animation


class CircleExpandAnimation(Animation):
    """Animation of a circle expanding from center."""
    
    def __init__(self, center: Tuple[int, int], max_radius: float, color: Tuple[int, int, int], duration_ms: int):
        super().__init__(duration_ms)
        self.center = center
        self.max_radius = max_radius
        self.color = color
    
    def render(self, screen: pygame.Surface, renderer) -> None:
        """Render the expanding circle."""
        if self.start_time is None:
            return
        
        progress = self.get_progress(self.current_time)
        current_radius = self.max_radius * progress
        
        if current_radius > 0:
            pygame.draw.circle(screen, self.color, self.center, int(current_radius), 2)  # Add border width


class TravelingDotAnimation(Animation):
    """Animation of a dot traveling along a line."""
    
    def __init__(self, start_pos: Tuple[int, int], end_pos: Tuple[int, int], 
                 radius: int, color: Tuple[int, int, int], duration_ms: int):
        super().__init__(duration_ms)
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.radius = radius
        self.color = color
    
    def render(self, screen: pygame.Surface, renderer) -> None:
        """Render the traveling dot."""
        if self.start_time is None:
            return
        
        progress = self.get_progress(self.current_time)
        
        # Linear interpolation between start and end positions
        x = self.start_pos[0] + (self.end_pos[0] - self.start_pos[0]) * progress
        y = self.start_pos[1] + (self.end_pos[1] - self.start_pos[1]) * progress
        
        pygame.draw.circle(screen, self.color, (int(x), int(y)), self.radius, 2)  # Add border width


class FlashAnimation(Animation):
    """Animation of a territory flashing between black and normal."""
    
    def __init__(self, territory_id: str, flash_count: int = 2, duration_ms: int = 200):
        super().__init__(duration_ms)
        self.territory_id = territory_id
        self.flash_count = flash_count
        self.state_duration = duration_ms // (flash_count * 2)  # Each state lasts this long
    
    def render(self, screen: pygame.Surface, renderer) -> None:
        """Render the flashing territory."""
        if self.start_time is None:
            return
        
        elapsed = self.current_time - self.start_time
        state_index = elapsed // self.state_duration
        
        # Alternate between black (odd states) and normal (even states)
        is_black = (state_index % 2) == 1
        
        if is_black:
            # Find the territory and render it black
            territory = None
            # We need to get the territory from the game map
            # For now, we'll store the territory position directly
            if hasattr(self, 'territory_pos'):
                radius = renderer.territory_radius if renderer else 30
                pygame.draw.circle(screen, (0, 0, 0), self.territory_pos, radius)


class SequenceAnimation(Animation):
    """Animation that plays multiple animations in sequence."""
    
    def __init__(self, animations: List[Animation]):
        # Calculate total duration
        total_duration = sum(anim.duration_ms for anim in animations)
        super().__init__(total_duration)
        
        self.animations = animations
        self.current_animation_index = 0
        self.animation_start_times: List[int] = []
    
    def start(self, current_time: int) -> None:
        """Start the sequence animation."""
        super().start(current_time)
        
        # Calculate start times for each animation
        cumulative_time = 0
        for animation in self.animations:
            self.animation_start_times.append(current_time + cumulative_time)
            cumulative_time += animation.duration_ms
    
    def render(self, screen: pygame.Surface, renderer) -> None:
        """Render the current animation in the sequence."""
        if self.start_time is None:
            return
        
        # Find which animation should be playing
        elapsed = self.current_time - self.start_time
        cumulative_time = 0
        
        for i, animation in enumerate(self.animations):
            if elapsed < cumulative_time + animation.duration_ms:
                # This animation should be playing
                animation.start_time = self.animation_start_times[i]
                animation.current_time = self.current_time  # Pass current time
                animation.render(screen, renderer)
                break
            cumulative_time += animation.duration_ms


def create_attack_animation(from_territory, to_territory, player_color: Tuple[int, int, int]) -> SequenceAnimation:
    """Create a complete attack animation sequence."""
    animations = []
    
    # 1. Source expand black (0.2s)
    animations.append(CircleExpandAnimation(
        center=(from_territory.x, from_territory.y),
        max_radius=30,  # Territory radius
        color=(0, 0, 0),  # Black
        duration_ms=200
    ))
    
    # 2. Source recolor (0.1s)
    animations.append(CircleExpandAnimation(
        center=(from_territory.x, from_territory.y),
        max_radius=30,  # Territory radius
        color=player_color,
        duration_ms=100
    ))
    
    # 3. Traveling dot (0.2s)
    animations.append(TravelingDotAnimation(
        start_pos=(from_territory.x, from_territory.y),
        end_pos=(to_territory.x, to_territory.y),
        radius=3,  # 3x edge width (edge is 2px, so dot is 6px diameter = 3px radius)
        color=player_color,
        duration_ms=200
    ))
    
    # 4. Target flash (0.2s) - store territory position for rendering
    flash_anim = FlashAnimation(
        territory_id=to_territory.id,
        flash_count=2,
        duration_ms=200
    )
    flash_anim.territory_pos = (to_territory.x, to_territory.y)
    animations.append(flash_anim)
    
    return SequenceAnimation(animations)


def create_reinforcement_animation(from_territory, to_territory, player_color: Tuple[int, int, int]) -> TravelingDotAnimation:
    """Create a reinforcement animation (just traveling dot)."""
    return TravelingDotAnimation(
        start_pos=(from_territory.x, from_territory.y),
        end_pos=(to_territory.x, to_territory.y),
        radius=3,  # 3x edge width
        color=player_color,
        duration_ms=200
    )
