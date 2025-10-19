"""
Name textbox UI component for territory renaming.
"""
import pygame
from typing import Optional, Tuple


class NameTextbox:
    """Textbox for renaming territories."""
    
    def __init__(self, territory_id: str, territory_pos: Tuple[int, int]):
        self.territory_id = territory_id
        self.territory_pos = territory_pos
        self.text = ""
        self.active = True
        self.cursor_visible = True
        self.cursor_timer = 0
        
        # Textbox dimensions
        textbox_width = 150
        textbox_height = 30
        
        # Position textbox above territory
        self.rect = pygame.Rect(
            territory_pos[0] - textbox_width // 2,
            territory_pos[1] - 60,
            textbox_width,
            textbox_height
        )
        
        # Colors
        self.colors = {
            'background': (40, 40, 40),
            'border': (150, 150, 150),
            'text': (255, 255, 255),
            'cursor': (255, 255, 255)
        }
    
    def render(self, screen: pygame.Surface) -> None:
        """Render the name textbox."""
        if not self.active:
            return
        
        # Draw background
        pygame.draw.rect(screen, self.colors['background'], self.rect)
        pygame.draw.rect(screen, self.colors['border'], self.rect, 2)
        
        # Draw text
        font = pygame.font.Font(None, 20)
        text_surface = font.render(self.text, True, self.colors['text'])
        screen.blit(text_surface, (self.rect.x + 5, self.rect.y + 5))
        
        # Draw cursor
        self.cursor_timer += 1
        if self.cursor_timer > 30:  # Blink every 30 frames
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0
        
        if self.cursor_visible:
            cursor_x = self.rect.x + 5 + text_surface.get_width()
            cursor_y = self.rect.y + 5
            pygame.draw.line(screen, self.colors['cursor'], 
                           (cursor_x, cursor_y), (cursor_x, cursor_y + 20), 2)
    
    def handle_event(self, event: pygame.event.Event) -> Optional[Tuple[str, str]]:
        """Handle events for the textbox. Returns (territory_id, new_name) or None."""
        if not self.active:
            return None
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                # Confirm rename
                if self.text.strip():
                    result = (self.territory_id, self.text.strip())
                    self.active = False
                    return result
                else:
                    # Cancel if empty
                    self.active = False
                    return None
            elif event.key == pygame.K_ESCAPE:
                # Cancel rename
                self.active = False
                return None
            elif event.key == pygame.K_BACKSPACE:
                # Remove last character
                self.text = self.text[:-1]
            else:
                # Add character (only allow printable characters)
                if event.unicode.isprintable() and len(self.text) < 30:
                    self.text += event.unicode
        
        return None
    
    def is_active(self) -> bool:
        """Check if the textbox is active."""
        return self.active
    
    def close(self) -> None:
        """Close the textbox."""
        self.active = False
    
    def set_text(self, text: str) -> None:
        """Set the initial text."""
        self.text = text
