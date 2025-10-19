"""
Save map dialog for the map editor.
"""
import pygame
from typing import Optional, Tuple


class SaveMapDialog:
    """Dialog for saving maps with filename input."""
    
    def __init__(self, screen_width: int = 1000, screen_height: int = 800):
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Dialog dimensions
        dialog_width = 400
        dialog_height = 200
        self.rect = pygame.Rect(
            (screen_width - dialog_width) // 2,
            (screen_height - dialog_height) // 2,
            dialog_width,
            dialog_height
        )
        
        # Input field
        input_height = 30
        self.input_rect = pygame.Rect(
            self.rect.x + 20,
            self.rect.y + 80,
            self.rect.width - 40,
            input_height
        )
        
        # Buttons
        button_width = 80
        button_height = 30
        self.save_button_rect = pygame.Rect(
            self.rect.x + self.rect.width - 180,
            self.rect.y + 140,
            button_width,
            button_height
        )
        self.cancel_button_rect = pygame.Rect(
            self.rect.x + self.rect.width - 90,
            self.rect.y + 140,
            button_width,
            button_height
        )
        
        # State
        self.active = True
        self.input_text = ""
        self.cursor_visible = True
        self.cursor_timer = 0
        
        # Colors
        self.colors = {
            'background': (60, 60, 60),
            'border': (150, 150, 150),
            'input_background': (40, 40, 40),
            'input_border': (100, 100, 100),
            'text': (255, 255, 255),
            'button_background': (100, 100, 100),
            'button_hover': (120, 120, 120),
            'button_text': (255, 255, 255)
        }
    
    def render(self, screen: pygame.Surface) -> None:
        """Render the save dialog."""
        if not self.active:
            return
        
        # Draw semi-transparent overlay
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # Draw dialog background
        pygame.draw.rect(screen, self.colors['background'], self.rect)
        pygame.draw.rect(screen, self.colors['border'], self.rect, 2)
        
        # Draw title
        font_large = pygame.font.Font(None, 24)
        title_text = "Save Map"
        title_surface = font_large.render(title_text, True, self.colors['text'])
        title_rect = title_surface.get_rect(center=(self.rect.centerx, self.rect.y + 30))
        screen.blit(title_surface, title_rect)
        
        # Draw prompt
        font_medium = pygame.font.Font(None, 18)
        prompt_text = "Enter map filename:"
        prompt_surface = font_medium.render(prompt_text, True, self.colors['text'])
        screen.blit(prompt_surface, (self.rect.x + 20, self.rect.y + 60))
        
        # Draw input field
        pygame.draw.rect(screen, self.colors['input_background'], self.input_rect)
        pygame.draw.rect(screen, self.colors['input_border'], self.input_rect, 2)
        
        # Draw input text
        font_small = pygame.font.Font(None, 20)
        text_surface = font_small.render(self.input_text, True, self.colors['text'])
        screen.blit(text_surface, (self.input_rect.x + 5, self.input_rect.y + 5))
        
        # Draw cursor
        self.cursor_timer += 1
        if self.cursor_timer > 30:  # Blink every 30 frames
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0
        
        if self.cursor_visible:
            cursor_x = self.input_rect.x + 5 + text_surface.get_width()
            cursor_y = self.input_rect.y + 5
            pygame.draw.line(screen, self.colors['text'], 
                           (cursor_x, cursor_y), (cursor_x, cursor_y + 20), 2)
        
        # Draw buttons
        self._render_button(screen, self.save_button_rect, "Save")
        self._render_button(screen, self.cancel_button_rect, "Cancel")
    
    def _render_button(self, screen: pygame.Surface, rect: pygame.Rect, text: str) -> None:
        """Render a button."""
        # Determine if button is hovered (simplified - would need mouse tracking)
        bg_color = self.colors['button_background']
        
        pygame.draw.rect(screen, bg_color, rect)
        pygame.draw.rect(screen, self.colors['border'], rect, 2)
        
        font = pygame.font.Font(None, 18)
        text_surface = font.render(text, True, self.colors['button_text'])
        text_rect = text_surface.get_rect(center=rect.center)
        screen.blit(text_surface, text_rect)
    
    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        """Handle events for the dialog. Returns filename if saved, None if cancelled."""
        if not self.active:
            return None
        
        # Only handle specific event types we care about
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                # Save with current filename
                if self.input_text.strip():
                    filename = self.input_text.strip()
                    self.active = False
                    return filename
            elif event.key == pygame.K_ESCAPE:
                # Cancel
                self.active = False
                return None
            elif event.key == pygame.K_BACKSPACE:
                # Remove last character
                self.input_text = self.input_text[:-1]
            else:
                # Add character (only allow alphanumeric and some special chars)
                if event.unicode and event.unicode.isprintable() and len(self.input_text) < 50:
                    self.input_text += event.unicode
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                pos = event.pos
                if self.save_button_rect.collidepoint(pos):
                    if self.input_text.strip():
                        filename = self.input_text.strip()
                        self.active = False
                        return filename
                elif self.cancel_button_rect.collidepoint(pos):
                    self.active = False
                    return None
        
        # Return None for all other event types to avoid infinite loops
        return None
    
    def is_active(self) -> bool:
        """Check if the dialog is active."""
        return self.active
    
    def close(self) -> None:
        """Close the dialog."""
        self.active = False
