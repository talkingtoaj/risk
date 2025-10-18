"""
Basic tests for the battle game components.
"""
import unittest
from game.map import Map, Territory
from game.player import Player, PlayerManager, PlayerType
from game.ai import RandomAI, AIManager
from game.game_state import GameState


class TestMap(unittest.TestCase):
    """Test the map system."""
    
    def setUp(self):
        self.map = Map()
        self.map.create_simple_map()
    
    def test_territory_creation(self):
        """Test that territories are created correctly."""
        territories = self.map.get_all_territories()
        self.assertEqual(len(territories), 6)
        
        # Check that territories have the expected properties
        territory_a = self.map.get_territory("A")
        self.assertIsNotNone(territory_a)
        self.assertEqual(territory_a.name, "North")
        self.assertEqual(territory_a.x, 300)
        self.assertEqual(territory_a.y, 100)
    
    def test_connections(self):
        """Test that connections work correctly."""
        # Territory A should be connected to B and F
        connected = self.map.get_connected_territories("A")
        self.assertIn("B", connected)
        self.assertIn("F", connected)
        self.assertEqual(len(connected), 2)
        
        # Check bidirectional connection
        self.assertTrue(self.map.are_connected("A", "B"))
        self.assertTrue(self.map.are_connected("B", "A"))
        self.assertFalse(self.map.are_connected("A", "C"))


class TestPlayerManager(unittest.TestCase):
    """Test the player management system."""
    
    def setUp(self):
        self.player_manager = PlayerManager()
        self.player_manager.setup_default_players()
    
    def test_player_creation(self):
        """Test that players are created correctly."""
        players = self.player_manager.get_all_players()
        self.assertEqual(len(players), 2)
        
        human_players = self.player_manager.get_human_players()
        ai_players = self.player_manager.get_ai_players()
        
        self.assertEqual(len(human_players), 1)
        self.assertEqual(len(ai_players), 1)
        
        self.assertEqual(human_players[0].name, "Player 1")
        self.assertEqual(ai_players[0].name, "AI Player")
    
    def test_turn_management(self):
        """Test turn management."""
        current_player = self.player_manager.get_current_player()
        self.assertEqual(current_player.name, "Player 1")
        
        next_player = self.player_manager.next_turn()
        self.assertEqual(next_player.name, "AI Player")
        
        next_player = self.player_manager.next_turn()
        self.assertEqual(next_player.name, "Player 1")


class TestAI(unittest.TestCase):
    """Test the AI system."""
    
    def setUp(self):
        self.map = Map()
        self.map.create_simple_map()
        
        # Set up territories with different owners
        self.map.set_territory_owner("A", "player1")
        self.map.set_territory_owner("B", "player1")
        self.map.set_territory_owner("C", "ai1")
        self.map.set_territory_owner("D", "ai1")
        self.map.set_territory_owner("E", "ai1")
        self.map.set_territory_owner("F", "player1")
        
        # Set armies
        self.map.set_territory_armies("A", 3)
        self.map.set_territory_armies("B", 2)
        self.map.set_territory_armies("C", 1)
        self.map.set_territory_armies("D", 2)
        self.map.set_territory_armies("E", 1)
        self.map.set_territory_armies("F", 1)
        
        self.ai = RandomAI("player1")
    
    def test_ai_move_generation(self):
        """Test that AI can generate valid moves."""
        from game.player import Player, PlayerType
        
        player = Player("player1", "Test Player", PlayerType.AI, (255, 0, 0))
        
        move = self.ai.make_move(self.map, player)
        
        if move:  # AI might not always find a valid move
            self.assertEqual(move["action"], "attack")
            self.assertIn("from_territory", move)
            self.assertIn("to_territory", move)
            self.assertIn("armies", move)
            
            # Verify the move is valid
            from_territory = self.map.get_territory(move["from_territory"])
            self.assertEqual(from_territory.owner, "player1")
            self.assertGreater(from_territory.armies, 1)


class TestGameState(unittest.TestCase):
    """Test the game state management."""
    
    def setUp(self):
        self.game_state = GameState()
        self.game_state.initialize_game()
    
    def test_game_initialization(self):
        """Test that the game initializes correctly."""
        self.assertIsNotNone(self.game_state.map)
        self.assertIsNotNone(self.game_state.player_manager)
        self.assertIsNotNone(self.game_state.ai_manager)
        
        # Check that territories are distributed
        territories = self.game_state.map.get_all_territories()
        self.assertEqual(len(territories), 6)
        
        # Check that all territories have owners
        for territory in territories:
            self.assertIsNotNone(territory.owner)
            self.assertGreater(territory.armies, 0)
    
    def test_attack_validation(self):
        """Test attack validation."""
        # This test would need specific territory setup
        # For now, just verify the method exists
        self.assertTrue(hasattr(self.game_state, 'can_attack'))
        self.assertTrue(hasattr(self.game_state, 'attack'))


if __name__ == "__main__":
    unittest.main()
