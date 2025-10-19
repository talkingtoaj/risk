"""
Core game state management for the battle game.
"""
from typing import Optional, Dict, List
from enum import Enum
from .map import Map, Territory, MapType
from .player import Player, PlayerManager, PlayerType
from .ai import AIManager
from .army_calculator import calculate_total_armies, get_army_breakdown
from .army_distributor import distribute_armies_randomly, apply_army_distribution


class GamePhase(Enum):
    """Phases of the game."""
    MAP_SELECTION = "map_selection"
    MAP_EDITOR = "map_editor"
    SETUP = "setup"
    PLAYING = "playing"
    ARMY_DISTRIBUTION = "army_distribution"
    GAME_OVER = "game_over"


class GameState:
    """Manages the overall game state."""
    
    def __init__(self):
        self.map = Map()
        self.player_manager = PlayerManager()
        self.ai_manager = AIManager()
        self.phase = GamePhase.MAP_SELECTION
        self.winner: Optional[Player] = None
        self.turn_count = 0
        self.selected_map_type: Optional[MapType] = None
    
    def set_selected_map(self, map_type: MapType, ai_player_count: int = 1) -> None:
        """Set the selected map type and transition to setup phase."""
        self.selected_map_type = map_type
        self.ai_player_count = ai_player_count
        self.phase = GamePhase.SETUP
        self.initialize_game()
    
    def initialize_game(self) -> None:
        """Initialize the game with the selected map."""
        if not self.selected_map_type:
            raise ValueError("No map selected. Call set_selected_map() first.")
        
        print("=== BATTLE GAME INITIALIZATION ===")
        
        # Create the map
        print(f"Creating {self.selected_map_type.value} map...")
        self.map.create_map(self.selected_map_type)
        print(f"Map created with {len(self.map.get_all_territories())} territories")
        
        # Set up default players
        print("Setting up players...")
        self.player_manager.setup_default_players(self.ai_player_count)
        players = self.player_manager.get_all_players()
        for player in players:
            print(f"  {player.name} ({player.player_type.value})")
        
        # Create AI instances for AI players
        print("Initializing AI...")
        for player in self.player_manager.get_ai_players():
            self.ai_manager.create_ai(player.id, "random")
            print(f"  AI created for {player.name}")
        
        # Distribute territories randomly
        self._distribute_territories()
        
        # Set initial armies
        print("\nSetting initial armies:")
        self._set_initial_armies()
        
        # Start the game
        self.phase = GamePhase.PLAYING
        current_player = self.get_current_player()
        print(f"\n=== GAME STARTED ===")
        print(f"First turn: {current_player.name}")
        print("Controls: Click territories to attack, Space to end turn, R to restart, Escape to quit")
        print("=" * 50)
    
    def _distribute_territories(self) -> None:
        """Distribute territories randomly among players."""
        territories = self.map.get_all_territories()
        players = self.player_manager.get_all_players()
        
        # Shuffle territories and assign to players
        import random
        random.shuffle(territories)
        
        print(f"Distributing {len(territories)} territories among {len(players)} players:")
        for i, territory in enumerate(territories):
            player = players[i % len(players)]
            self.map.set_territory_owner(territory.id, player.id)
            print(f"  {territory.name} ({territory.id}) -> {player.name}")
    
    def _set_initial_armies(self) -> None:
        """Set initial armies for each territory."""
        import random
        territories = self.map.get_all_territories()
        
        # Each territory starts with 1-6 random armies
        for territory in territories:
            armies = random.randint(1, 6)
            self.map.set_territory_armies(territory.id, armies)
            print(f"Territory {territory.name} ({territory.id}) starts with {armies} armies")
    
    def get_current_player(self) -> Optional[Player]:
        """Get the current active player."""
        return self.player_manager.get_current_player()
    
    def next_turn(self) -> Player:
        """Move to the next player's turn."""
        # Calculate and distribute armies for the current player before moving to next
        current_player = self.get_current_player()
        if current_player:
            self._distribute_armies_for_player(current_player)
        
        self.turn_count += 1
        return self.player_manager.next_turn()
    
    def _distribute_armies_for_player(self, player: Player) -> None:
        """Distribute armies for a player at the start of their turn."""
        # Calculate total armies
        total_armies = calculate_total_armies(player.id, self)
        breakdown = get_army_breakdown(player.id, self)
        
        print(f"\n=== ARMY DISTRIBUTION FOR {player.name.upper()} ===")
        print(f"Territories owned: {breakdown['territories_owned']}")
        print(f"Base armies: {breakdown['base_armies']}")
        print(f"Continent bonus: {breakdown['continent_bonus']}")
        print(f"Total armies: {breakdown['total_armies']}")
        
        if breakdown['controlled_continents']:
            print(f"Controlled continents: {', '.join(breakdown['controlled_continents'])}")
        
        if total_armies > 0:
            # Distribute armies randomly
            armies_per_territory = distribute_armies_randomly(player.id, total_armies, self)
            apply_army_distribution(player.id, armies_per_territory, self)
            
            print("Army distribution:")
            for territory_id, armies_added in armies_per_territory.items():
                territory = self.map.get_territory(territory_id)
                if territory and armies_added > 0:
                    print(f"  {territory.name} ({territory_id}): +{armies_added} armies")
        
        print("=" * 50)
    
    def can_attack(self, from_territory_id: str, to_territory_id: str, player_id: str) -> bool:
        """Check if a player can attack from one territory to another."""
        from_territory = self.map.get_territory(from_territory_id)
        to_territory = self.map.get_territory(to_territory_id)
        
        if not from_territory or not to_territory:
            return False
        
        # Check ownership
        if from_territory.owner != player_id:
            return False
        
        # Check if territories are connected
        if not self.map.are_connected(from_territory_id, to_territory_id):
            return False
        
        # Check if has enough armies
        if from_territory.armies < 2:
            return False
        
        return True
    
    def attack(self, from_territory_id: str, to_territory_id: str, armies: int, player_id: str) -> Dict:
        """Execute an attack between territories."""
        if not self.can_attack(from_territory_id, to_territory_id, player_id):
            return {"success": False, "message": "Invalid attack"}
        
        from_territory = self.map.get_territory(from_territory_id)
        to_territory = self.map.get_territory(to_territory_id)
        
        # Ensure we don't attack with more armies than available
        armies = min(armies, from_territory.armies - 1)
        
        # Simple battle resolution (can be made more complex later)
        attacker_dice = min(armies, 3)  # Max 3 dice for attacker
        defender_dice = min(to_territory.armies, 2, attacker_dice)  # Max 2 dice for defender, but never more than attacker
        
        print(f"  🎲 Attacker rolls {attacker_dice} dice, Defender rolls {defender_dice} dice")
        
        # Roll dice (simplified - in real RISK you'd roll actual dice)
        import random
        attacker_rolls = sorted([random.randint(1, 6) for _ in range(attacker_dice)], reverse=True)
        defender_rolls = sorted([random.randint(1, 6) for _ in range(defender_dice)], reverse=True)
        
        attacker_losses = 0
        defender_losses = 0
        
        # Compare dice
        for i in range(min(len(attacker_rolls), len(defender_rolls))):
            if attacker_rolls[i] > defender_rolls[i]:
                defender_losses += 1
            else:
                attacker_losses += 1
        
        # Apply losses
        new_from_armies = from_territory.armies - attacker_losses
        new_to_armies = to_territory.armies - defender_losses
        
        if new_to_armies <= 0:
            # Territory conquered - armies move in
            armies_moving_in = armies - attacker_losses
            self.map.set_territory_owner(to_territory_id, player_id)
            self.map.set_territory_armies(to_territory_id, armies_moving_in)
            # Attacking territory loses the armies that moved
            self.map.set_territory_armies(from_territory_id, from_territory.armies - armies)
            conquered = True
            print(f"  🏰 {armies_moving_in} armies moved into conquered territory")
        else:
            # Attack failed - only apply casualties
            self.map.set_territory_armies(from_territory_id, new_from_armies)
            self.map.set_territory_armies(to_territory_id, new_to_armies)
            conquered = False
        
        return {
            "success": True,
            "conquered": conquered,
            "attacker_losses": attacker_losses,
            "defender_losses": defender_losses,
            "attacker_rolls": attacker_rolls,
            "defender_rolls": defender_rolls
        }
    
    def check_win_condition(self) -> Optional[Player]:
        """Check if any player has won the game."""
        players = self.player_manager.get_all_players()
        total_territories = len(self.map.get_all_territories())
        
        for player in players:
            owned_territories = self.map.get_territories_by_owner(player.id)
            if len(owned_territories) == total_territories:
                self.winner = player
                self.phase = GamePhase.GAME_OVER
                return player
        
        return None
    
    def get_game_status(self) -> Dict:
        """Get current game status information."""
        current_player = self.get_current_player()
        status = {
            "phase": self.phase.value,
            "current_player": current_player.name if current_player else None,
            "turn_count": self.turn_count,
            "winner": self.winner.name if self.winner else None,
            "territories": {},
            "continents": {}
        }
        
        # Add territory information
        for territory in self.map.get_all_territories():
            status["territories"][territory.id] = {
                "name": territory.name,
                "owner": territory.owner,
                "armies": territory.armies,
                "x": territory.x,
                "y": territory.y
            }
        
        # Add continent information for current player
        if current_player:
            continent_info = self._get_player_continent_info(current_player.id)
            status["continents"] = continent_info
        
        return status
    
    def _get_player_continent_info(self, player_id: str) -> Dict:
        """Get continent information for a specific player."""
        controlled_continents = self.map.get_continents_by_owner(player_id)
        total_bonus = sum(continent.bonus_armies for continent in controlled_continents)
        territories_owned = len(self.map.get_territories_by_owner(player_id))
        
        return {
            "controlled": [continent.name for continent in controlled_continents],
            "total_bonus": total_bonus,
            "territories_owned": territories_owned
        }
