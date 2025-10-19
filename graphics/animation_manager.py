"""
Animation management system for the battle game.
"""
import pygame
from typing import List, Optional
from abc import ABC, abstractmethod
from collections import deque


class Animation(ABC):
    """Base class for all animations."""
    
    def __init__(self, duration_ms: int):
        self.start_time: Optional[int] = None
        self.duration_ms = duration_ms
        self.current_time: int = 0
    
    def start(self, current_time: int) -> None:
        """Start the animation at the given time."""
        self.start_time = current_time
    
    def is_finished(self, current_time: int) -> bool:
        """Check if the animation is finished."""
        if self.start_time is None:
            return False
        return (current_time - self.start_time) >= self.duration_ms
    
    def get_progress(self, current_time: int) -> float:
        """Get animation progress from 0.0 to 1.0."""
        if self.start_time is None:
            return 0.0
        
        elapsed = current_time - self.start_time
        progress = elapsed / self.duration_ms
        return max(0.0, min(1.0, progress))  # Clamp between 0.0 and 1.0
    
    @abstractmethod
    def render(self, screen: pygame.Surface, renderer) -> None:
        """Render the animation."""
        pass


class AnimationManager:
    """Manages all active animations."""
    
    def __init__(self):
        self.active_animations: List[Animation] = []
        self.pending_animations: deque = deque()
        self.current_time: int = 0
    
    def add_animation(self, animation: Animation) -> None:
        """Add an animation to be played."""
        self.pending_animations.append(animation)
    
    def update(self, current_time: int) -> None:
        """Update all animations."""
        self.current_time = current_time
        
        # Start pending animations
        while self.pending_animations:
            animation = self.pending_animations.popleft()
            animation.start(current_time)
            self.active_animations.append(animation)
        
        # Update and remove finished animations
        self.active_animations = [
            anim for anim in self.active_animations 
            if not anim.is_finished(current_time)
        ]
    
    def render(self, screen: pygame.Surface, renderer) -> None:
        """Render all active animations."""
        for animation in self.active_animations:
            animation.current_time = self.current_time
            animation.render(screen, renderer)
    
    def is_playing(self) -> bool:
        """Check if any animations are currently playing."""
        return len(self.active_animations) > 0 or len(self.pending_animations) > 0
    
    def clear(self) -> None:
        """Clear all animations."""
        self.active_animations.clear()
        self.pending_animations.clear()
