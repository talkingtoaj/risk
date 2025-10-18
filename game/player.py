"""
Player management system for the battle game.
"""
from typing import List, Optional
from dataclasses import dataclass
from enum import Enum


class PlayerType(Enum):
    """Types of players in the game."""
    HUMAN = "human"
    AI = "ai"


@dataclass
class Player:
    """Represents a player in the game."""
    id: str
    name: str
    player_type: PlayerType
    color: tuple  # RGB color for rendering
    territories_owned: int = 0
    armies_available: int = 0


class PlayerManager:
    """Manages players in the game."""
    
    # AI player configuration
    AI_COLORS = [(0, 0, 255), (0, 255, 0), (255, 255, 0), (255, 0, 255)]  # Blue, Green, Yellow, Purple
    AI_NAMES = ["Bot Alpha", "Bot Beta", "Bot Gamma", "Bot Delta"]
    
    def __init__(self):
        self.players: List[Player] = []
        self.current_player_index: int = 0
    
    def add_player(self, player: Player) -> None:
        """Add a player to the game."""
        self.players.append(player)
    
    def get_current_player(self) -> Optional[Player]:
        """Get the current active player."""
        if not self.players:
            return None
        return self.players[self.current_player_index]
    
    def next_turn(self) -> Player:
        """Move to the next player's turn."""
        if not self.players:
            raise ValueError("No players in the game")
        
        self.current_player_index = (self.current_player_index + 1) % len(self.players)
        return self.get_current_player()
    
    def get_player_by_id(self, player_id: str) -> Optional[Player]:
        """Get a player by their ID."""
        for player in self.players:
            if player.id == player_id:
                return player
        return None
    
    def get_all_players(self) -> List[Player]:
        """Get all players in the game."""
        return self.players.copy()
    
    def get_human_players(self) -> List[Player]:
        """Get all human players."""
        return [p for p in self.players if p.player_type == PlayerType.HUMAN]
    
    def get_ai_players(self) -> List[Player]:
        """Get all AI players."""
        return [p for p in self.players if p.player_type == PlayerType.AI]
    
    def setup_default_players(self, num_ai_players: int = 1) -> None:
        """Set up default players for testing."""
        # Clear existing players
        self.players.clear()
        self.current_player_index = 0
        
        # Add a human player
        human_player = Player(
            id="player1",
            name="Player 1",
            player_type=PlayerType.HUMAN,
            color=(255, 0, 0)  # Red
        )
        self.add_player(human_player)
        
        # Add AI players
        for i in range(num_ai_players):
            ai_player = Player(
                id=f"ai{i + 1}",
                name=self.AI_NAMES[i],
                player_type=PlayerType.AI,
                color=self.AI_COLORS[i]
            )
            self.add_player(ai_player)
