"""
UI components for the map editor.
"""
import pygame
from typing import Callable, Tuple, Optional
from game.map_editor_state import EditorMode


class EditorToolButton:
    """A tool button for the map editor toolbar."""
    
    def __init__(self, mode: EditorMode, icon_renderer: Callable, rect: pygame.Rect):
        self.mode = mode
        self.icon_renderer = icon_renderer
        self.rect = rect
        self.is_selected = False
        self.is_hovered = False
        
        # Colors
        self.colors = {
            'background': (80, 80, 80),
            'background_hover': (100, 100, 100),
            'background_selected': (120, 120, 120),
            'border': (150, 150, 150),
            'border_selected': (200, 200, 200),
            'text': (255, 255, 255)
        }
    
    def render(self, screen: pygame.Surface) -> None:
        """Render the tool button."""
        # Determine background color
        if self.is_selected:
            bg_color = self.colors['background_selected']
            border_color = self.colors['border_selected']
        elif self.is_hovered:
            bg_color = self.colors['background_hover']
            border_color = self.colors['border']
        else:
            bg_color = self.colors['background']
            border_color = self.colors['border']
        
        # Draw background
        pygame.draw.rect(screen, bg_color, self.rect)
        pygame.draw.rect(screen, border_color, self.rect, 2)
        
        # Draw icon
        icon_rect = pygame.Rect(
            self.rect.x + 8,
            self.rect.y + 8,
            self.rect.width - 16,
            self.rect.height - 30
        )
        self.icon_renderer(screen, icon_rect)
        
        # Draw mode name
        font = pygame.font.Font(None, 16)
        mode_text = self.mode.value.replace('_', ' ').title()
        text_surface = font.render(mode_text, True, self.colors['text'])
        text_rect = text_surface.get_rect(center=(self.rect.centerx, self.rect.bottom - 10))
        screen.blit(text_surface, text_rect)
    
    def is_clicked(self, pos: Tuple[int, int]) -> bool:
        """Check if the button was clicked at the given position."""
        return self.rect.collidepoint(pos)
    
    def set_hovered(self, hovered: bool) -> None:
        """Set the hover state."""
        self.is_hovered = hovered
    
    def set_selected(self, selected: bool) -> None:
        """Set the selected state."""
        self.is_selected = selected


class Button:
    """A simple button UI component."""
    
    def __init__(self, text: str, rect: pygame.Rect):
        self.text = text
        self.rect = rect
        self.is_hovered = False
        
        # Colors
        self.colors = {
            'background': (100, 100, 100),
            'background_hover': (120, 120, 120),
            'border': (150, 150, 150),
            'text': (255, 255, 255)
        }
    
    def render(self, screen: pygame.Surface) -> None:
        """Render the button."""
        # Determine background color
        bg_color = self.colors['background_hover'] if self.is_hovered else self.colors['background']
        
        # Draw background
        pygame.draw.rect(screen, bg_color, self.rect)
        pygame.draw.rect(screen, self.colors['border'], self.rect, 2)
        
        # Draw text
        font = pygame.font.Font(None, 20)
        text_surface = font.render(self.text, True, self.colors['text'])
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
    
    def is_clicked(self, pos: Tuple[int, int]) -> bool:
        """Check if the button was clicked at the given position."""
        return self.rect.collidepoint(pos)
    
    def set_hovered(self, hovered: bool) -> None:
        """Set the hover state."""
        self.is_hovered = hovered


# Icon rendering functions for different editor modes
def draw_add_territory_icon(screen: pygame.Surface, rect: pygame.Rect) -> None:
    """Draw the add territory icon (plus sign)."""
    center_x = rect.centerx
    center_y = rect.centery
    size = min(rect.width, rect.height) // 2  # Larger icon
    
    # Draw plus sign
    pygame.draw.line(screen, (255, 255, 255), 
                    (center_x - size, center_y), (center_x + size, center_y), 4)
    pygame.draw.line(screen, (255, 255, 255), 
                    (center_x, center_y - size), (center_x, center_y + size), 4)


def draw_remove_territory_icon(screen: pygame.Surface, rect: pygame.Rect) -> None:
    """Draw the remove territory icon (X sign)."""
    center_x = rect.centerx
    center_y = rect.centery
    size = min(rect.width, rect.height) // 2  # Larger icon
    
    # Draw X
    pygame.draw.line(screen, (255, 100, 100), 
                    (center_x - size, center_y - size), (center_x + size, center_y + size), 4)
    pygame.draw.line(screen, (255, 100, 100), 
                    (center_x + size, center_y - size), (center_x - size, center_y + size), 4)


def draw_add_edge_icon(screen: pygame.Surface, rect: pygame.Rect) -> None:
    """Draw the add edge icon (line with circles)."""
    center_x = rect.centerx
    center_y = rect.centery
    size = min(rect.width, rect.height) // 3  # Keep smaller for this icon
    
    # Draw two circles connected by a line
    pygame.draw.circle(screen, (255, 255, 255), 
                      (center_x - size, center_y), size // 2, 3)
    pygame.draw.circle(screen, (255, 255, 255), 
                      (center_x + size, center_y), size // 2, 3)
    pygame.draw.line(screen, (255, 255, 255), 
                    (center_x - size, center_y), (center_x + size, center_y), 3)


def draw_rename_icon(screen: pygame.Surface, rect: pygame.Rect) -> None:
    """Draw the rename territory icon (letter A)."""
    center_x = rect.centerx
    center_y = rect.centery
    
    # Draw letter A
    font = pygame.font.Font(None, 32)  # Larger font
    text_surface = font.render("A", True, (255, 255, 255))
    text_rect = text_surface.get_rect(center=(center_x, center_y))
    screen.blit(text_surface, text_rect)


def draw_add_continent_icon(screen: pygame.Surface, rect: pygame.Rect) -> None:
    """Draw the add continent territory icon (plus with circle)."""
    center_x = rect.centerx
    center_y = rect.centery
    size = min(rect.width, rect.height) // 2  # Larger icon
    
    # Draw circle
    pygame.draw.circle(screen, (255, 255, 255), (center_x, center_y), size, 3)
    
    # Draw plus sign inside
    pygame.draw.line(screen, (255, 255, 255), 
                    (center_x - size//2, center_y), (center_x + size//2, center_y), 3)
    pygame.draw.line(screen, (255, 255, 255), 
                    (center_x, center_y - size//2), (center_x, center_y + size//2), 3)


def draw_remove_continent_icon(screen: pygame.Surface, rect: pygame.Rect) -> None:
    """Draw the remove continent territory icon (X with circle)."""
    center_x = rect.centerx
    center_y = rect.centery
    size = min(rect.width, rect.height) // 2  # Larger icon
    
    # Draw circle
    pygame.draw.circle(screen, (255, 100, 100), (center_x, center_y), size, 3)
    
    # Draw X inside
    pygame.draw.line(screen, (255, 100, 100), 
                    (center_x - size//2, center_y - size//2), (center_x + size//2, center_y + size//2), 3)
    pygame.draw.line(screen, (255, 100, 100), 
                    (center_x + size//2, center_y - size//2), (center_x - size//2, center_y + size//2), 3)
