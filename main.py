"""
Main game loop for the battle game.
"""
import pygame
import sys
import os
from typing import Optional
from game.game_state import GameState, GamePhase
from game.player import PlayerType
from game.map import MapType
from game.map_selector import MapSelector
from game.map_editor import MapEditor
from graphics.scenario_browser import ScenarioBrowser
from graphics.renderer import Renderer
from graphics.animation_manager import AnimationManager
from graphics.animations import create_attack_animation, create_reinforcement_animation
from game.ai_integration import AIIntegration
from game.ai_interface import AttackAction, ReinforceAction, EndTurnAction


class BattleGame:
    """Main game class that handles the game loop."""
    
    def __init__(self):
        self.game_state = GameState()
        self.renderer = Renderer()
        self.map_selector = MapSelector()
        self.map_editor: Optional[MapEditor] = None
        self.running = True
        
        # Animation system
        self.animation_manager = AnimationManager()
        
        # Territory selection state
        self.selected_territory: Optional[str] = None
        
        # Previous action tracking for smarter click handling
        self.previous_action_source_territory: Optional[str] = None
        self.previous_action_target_territory: Optional[str] = None
        
        # AI turn tracking
        self.ai_turn_in_progress = False
        
        # Initialize AI integration
        self.ai_integration = AIIntegration()
        # AI will be set up when map is selected with player count
        
        # File control system
        self.file_control_enabled = True
        self.last_file_check = 0
        self.file_check_interval = 1.0  # Check every 1 second
        
        # File paths
        self.state_file = "game_state.txt"
        self.move_file = "player_move.txt"
        self.ai_move_file = "ai_move.txt"
    
    def run(self) -> None:
        """Run the main game loop with file polling."""
        # Main game loop
        clock = pygame.time.Clock()
        
        while self.running:
            current_time = pygame.time.get_ticks() / 1000.0
            
            # Handle events
            self._handle_events()
            
            # Update game state
            self._update_game()
            
            # Render the game
            self._render_game()
            
            # Update display
            pygame.display.flip()
            
            # Control frame rate
            clock.tick(60)
        
        # Cleanup
        self.renderer.cleanup()
    
    def _handle_events(self) -> None:
        """Handle pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif self.game_state.phase == GamePhase.MAP_EDITOR:
                # Handle map editor events
                if self.map_editor:
                    result = self.map_editor.handle_event(event)
                    if result == 'back':
                        self.game_state.phase = GamePhase.MAP_SELECTION
                        self.map_editor = None
            
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._handle_mouse_click(event)
    
    def _handle_keydown(self, event) -> None:
        """Handle keyboard input."""
        if event.key == pygame.K_ESCAPE:
            self.running = False
        elif self.game_state.phase == GamePhase.MAP_SELECTION:
            # Handle map selection
            if event.key == pygame.K_1:
                ai_count = self.map_selector.get_ai_player_count()
                self.game_state.set_selected_map(MapType.SIMPLE_RING, ai_count)
                self.ai_integration.setup_default_ai(ai_count)
            elif event.key == pygame.K_2:
                ai_count = self.map_selector.get_ai_player_count()
                self.game_state.set_selected_map(MapType.CROSS_PATTERN, ai_count)
                self.ai_integration.setup_default_ai(ai_count)
            elif event.key == pygame.K_3:
                ai_count = self.map_selector.get_ai_player_count()
                self.game_state.set_selected_map(MapType.COMPLEX_NETWORK, ai_count)
                self.ai_integration.setup_default_ai(ai_count)
            elif event.key == pygame.K_4:
                # Open scenario browser
                self.map_selector.scenario_browser = ScenarioBrowser(self.map_selector.width, self.map_selector.height)
            elif event.key == pygame.K_6:
                # Start map editor
                self.start_map_editor()
        elif self.game_state.phase == GamePhase.PLAYING:
            # Handle game controls
            if event.key == pygame.K_SPACE:
                # End turn (only for human players)
                current_player = self.game_state.get_current_player()
                if current_player and current_player.player_type == PlayerType.HUMAN:
                    self._end_turn()
                else:
                    # For AI players, trigger AI move manually
                    self._trigger_ai_turn()
            elif event.key == pygame.K_r:
                # Restart game
                self._restart_game()
            elif event.key == pygame.K_f:
                # Toggle file control
                self.file_control_enabled = not self.file_control_enabled
                print(f"📁 File control {'enabled' if self.file_control_enabled else 'disabled'}")
    
    def _handle_mouse_click(self, event) -> None:
        """Handle mouse clicks."""
        if event.button == 1:  # Left click
            if self.game_state.phase == GamePhase.MAP_SELECTION:
                # Handle map selection
                map_selected = self.map_selector.handle_event(event)
                if map_selected:
                    if map_selected == "editor":
                        # Start map editor
                        self.start_map_editor()
                    elif map_selected == "load_scenario":
                        # Load selected scenario and start game
                        selected_scenario = self.map_selector.get_selected_scenario()
                        if selected_scenario:
                            self._load_custom_scenario(selected_scenario)
                    elif isinstance(map_selected, str) and map_selected != "editor" and map_selected != "load_scenario":
                        # Custom scenario selected
                        self._load_custom_scenario(map_selected)
                    else:
                        # Regular map selection
                        selected_map = self.map_selector.get_selected_map()
                        selected_custom_map = self.map_selector.get_selected_custom_map()
                        ai_count = self.map_selector.get_ai_player_count()
                        
                        if selected_map:
                            self.game_state.set_selected_map(selected_map, ai_count)
                            self.ai_integration.setup_default_ai(ai_count)
                        elif selected_custom_map:
                            # Load custom map
                            custom_map = self.map_selector.load_custom_map(selected_custom_map)
                            if custom_map:
                                self.game_state.map = custom_map
                                self.game_state.selected_map_type = None  # Custom map
                                self.game_state.ai_player_count = ai_count
                                self.game_state.phase = GamePhase.SETUP
                                self.game_state.initialize_game()
                                self.ai_integration.setup_default_ai(ai_count)
            elif self.game_state.phase == GamePhase.PLAYING:
                # Handle territory clicks
                territory = self.renderer.get_territory_at_position(event.pos, self.game_state.map)
                
                if territory:
                    current_player = self.game_state.get_current_player()
                    
                    # Only allow human players to make moves (and not during animations)
                    if (current_player and 
                        current_player.player_type == PlayerType.HUMAN and
                        not self.animation_manager.is_playing()):
                        self._handle_territory_click(territory.id)
    
    def _can_attack_from_previous_source(self, target_territory_id: str) -> bool:
        """Check if we can attack target territory from previous action source."""
        if not self.previous_action_source_territory:
            return False
        
        # Check if territories are connected
        if not self.game_state.map.are_connected(self.previous_action_source_territory, target_territory_id):
            return False
        
        # Check if source territory has enough armies
        source_territory = self.game_state.map.get_territory(self.previous_action_source_territory)
        if not source_territory or source_territory.armies < 2:
            return False
        
        # Check if source territory is still owned by current player
        current_player = self.game_state.get_current_player()
        if not current_player or source_territory.owner != current_player.id:
            return False
        
        return True
    
    def _try_attack_from_previous_source(self, target_territory_id: str) -> bool:
        """Try to attack target territory using previous action source. Returns True if successful."""
        if not self._can_attack_from_previous_source(target_territory_id):
            return False
        
        # Set selected territory to previous source
        self.selected_territory = self.previous_action_source_territory
        
        # Execute the attack
        return self._execute_attack(self.previous_action_source_territory, target_territory_id)
    
    def _execute_attack(self, from_territory_id: str, to_territory_id: str) -> bool:
        """Execute an attack between two territories. Returns True if successful."""
        current_player = self.game_state.get_current_player()
        if not current_player:
            return False
        
        from_territory = self.game_state.map.get_territory(from_territory_id)
        to_territory = self.game_state.map.get_territory(to_territory_id)
        
        if not from_territory or not to_territory:
            return False
        
        # Determine how many armies to attack with
        max_armies = from_territory.armies - 1  # Must leave at least 1 army behind
        armies_to_attack = min(max_armies, 3)  # Attack with up to 3 armies (RISK rule)
        
        print(f"Attacking {to_territory.name} from {from_territory.name} with {armies_to_attack} armies (max)")
        
        # Create attack animation
        attack_anim = create_attack_animation(from_territory, to_territory, current_player.color)
        self.animation_manager.add_animation(attack_anim)
        
        result = self.game_state.attack(from_territory_id, to_territory_id, armies_to_attack, current_player.id)
        
        if result["success"]:
            print(f"✓ Attack successful!")
            print(f"  Attacker rolls: {result['attacker_rolls']}")
            print(f"  Defender rolls: {result['defender_rolls']}")
            print(f"  Attacker losses: {result['attacker_losses']}")
            print(f"  Defender losses: {result['defender_losses']}")
            
            if result["conquered"]:
                print(f"🎉 TERRITORY CONQUERED! {to_territory.name} is now yours!")
            
            # Update previous action tracking
            self.previous_action_source_territory = from_territory_id
            self.previous_action_target_territory = to_territory_id
            
            # Check for win condition
            winner = self.game_state.check_win_condition()
            if winner:
                print(f"🏆 GAME OVER! {winner.name} WINS!")
            
            return True
        else:
            print(f"✗ Attack failed: {result['message']}")
            return False
    
    def _execute_reinforcement(self, from_territory_id: str, to_territory_id: str) -> bool:
        """Execute a reinforcement move between territories. Returns True if successful."""
        current_player = self.game_state.get_current_player()
        if not current_player:
            return False
        
        from_territory = self.game_state.map.get_territory(from_territory_id)
        to_territory = self.game_state.map.get_territory(to_territory_id)
        
        if not from_territory or not to_territory:
            return False
        
        if from_territory.armies <= 1:
            print(f"✗ Cannot reinforce from {from_territory.name} - needs 2+ armies")
            return False
        
        # Calculate armies to move
        max_armies = from_territory.armies - 1  # Must leave at least 1 army behind
        armies_to_move = max_armies  # Move maximum armies
        
        print(f"\n🔄 REINFORCE: Move armies from {from_territory.name} to {to_territory.name}")
        print(f"Available armies to move: {max_armies}")
        print(f"Moving {armies_to_move} armies from {from_territory.name} to {to_territory.name}")
        
        # Create reinforcement animation
        reinforce_anim = create_reinforcement_animation(from_territory, to_territory, current_player.color)
        self.animation_manager.add_animation(reinforce_anim)
        
        # Execute the reinforce move
        success = self._execute_reinforce_move(from_territory_id, to_territory_id, armies_to_move, current_player.id)
        
        if success:
            print(f"✓ Reinforce successful! Moved {armies_to_move} armies")
            # End turn after successful reinforcement
            print("🔄 Reinforcement complete - ending turn")
            self._end_turn()
            return True
        else:
            print(f"✗ Reinforce failed")
            return False
    
    def _clear_selection(self) -> None:
        """Clear the current territory selection."""
        self.selected_territory = None
        print("Selection cleared")
    
    def _handle_territory_click(self, territory_id: str) -> None:
        """Handle clicking on a territory with clear, focused logic."""
        current_player = self.game_state.get_current_player()
        territory = self.game_state.map.get_territory(territory_id)
        
        if not current_player or not territory:
            print("No current player or territory not found")
            return
        
        print(f"\n--- {current_player.name} clicked on {territory.name} ({territory_id}) ---")
        print(f"Territory owner: {territory.owner}, Armies: {territory.armies}")
        
        # Case 1: Clicking on enemy territory
        if territory.owner != current_player.id:
            self._handle_enemy_territory_click(territory_id)
        
        # Case 2: Clicking on own territory
        else:
            self._handle_own_territory_click(territory_id)
    
    def _handle_enemy_territory_click(self, territory_id: str) -> None:
        """Handle clicking on an enemy territory."""
        # If we have a selected territory, attack immediately
        if self.selected_territory:
            if self.game_state.map.are_connected(self.selected_territory, territory_id):
                success = self._execute_attack(self.selected_territory, territory_id)
                if success:
                    self._clear_selection()
            else:
                print(f"✗ Cannot attack {territory_id} - not connected to selected territory")
            return
        
        # If no territory selected, try to use previous action source
        if self._try_attack_from_previous_source(territory_id):
            self._clear_selection()
            return
        
        # If we can't attack, inform the player
        print(f"✗ Cannot attack {territory_id} - select your territory first")
    
    def _handle_own_territory_click(self, territory_id: str) -> None:
        """Handle clicking on your own territory."""
        territory = self.game_state.map.get_territory(territory_id)
        
        # If no territory selected, try to select this one
        if not self.selected_territory:
            if territory.armies > 1:
                self.selected_territory = territory_id
                print(f"✓ Selected territory: {territory.name} (can attack)")
            else:
                print(f"✗ Cannot select {territory.name} - needs 2+ armies to attack")
            return
        
        # If clicking the same territory, clear selection
        if self.selected_territory == territory_id:
            self._clear_selection()
            return
        
        # If we have a selected territory and clicked a different own territory, try reinforcement
        if self.game_state.map.are_connected(self.selected_territory, territory_id):
            success = self._execute_reinforcement(self.selected_territory, territory_id)
            if not success:
                self._clear_selection()
        else:
            print(f"✗ Cannot reinforce to {territory.name} - not connected to selected territory")
            self._clear_selection()
    
    def _execute_reinforce_move(self, from_territory_id: str, to_territory_id: str, armies: int, player_id: str) -> bool:
        """Execute a reinforce move between territories."""
        from_territory = self.game_state.map.get_territory(from_territory_id)
        to_territory = self.game_state.map.get_territory(to_territory_id)
        
        if not from_territory or not to_territory:
            return False
        
        # Validate the reinforce move
        if from_territory.owner != player_id or to_territory.owner != player_id:
            print("✗ Both territories must be owned by the same player")
            return False
        
        if not self.game_state.map.are_connected(from_territory_id, to_territory_id):
            print("✗ Territories must be connected")
            return False
        
        if armies <= 0 or armies >= from_territory.armies:
            print("✗ Invalid army count")
            return False
        
        # Execute the move
        from_territory.armies -= armies
        to_territory.armies += armies
        
        print(f"✓ Moved {armies} armies from {from_territory.name} to {to_territory.name}")
        print(f"  {from_territory.name}: {from_territory.armies + armies} → {from_territory.armies} armies")
        print(f"  {to_territory.name}: {to_territory.armies - armies} → {to_territory.armies} armies")
        
        return True
    
    def _trigger_ai_turn(self) -> None:
        """Trigger AI turn manually (for debugging/testing)."""
        current_player = self.game_state.get_current_player()
        if current_player and current_player.player_type == PlayerType.AI:
            print(f"\n--- TRIGGERING AI TURN FOR {current_player.name} ---")
            try:
                self._make_ai_move()
            except Exception as e:
                print(f"🤖 AI {current_player.name} encountered an error: {e}")
                print("🤖 Continuing to next player...")
            
            # Move to next player after AI turn
            next_player = self.game_state.next_turn()
            self.selected_territory = None
            self.ai_turn_in_progress = False
            
            print(f"✓ AI turn completed. Next player: {next_player.name}")
            print(f"Turn #{self.game_state.turn_count}")
        else:
            print("🤖 Not an AI player's turn")
            self.ai_turn_in_progress = False
    
    def _end_turn(self) -> None:
        """End the current player's turn (for human players)."""
        current_player = self.game_state.get_current_player()
        print(f"\n--- ENDING TURN FOR {current_player.name} ---")
        
        # Move to next player
        next_player = self.game_state.next_turn()
        self.selected_territory = None
        
        print(f"✓ Turn ended. Next player: {next_player.name}")
        print(f"Turn #{self.game_state.turn_count}")
    
    def _make_ai_move(self) -> None:
        """Make moves for the AI player using new AI system."""
        current_player = self.game_state.get_current_player()
        
        if not current_player or current_player.player_type != PlayerType.AI:
            return
        
        print(f"🤖 AI {current_player.name} is thinking...")
        
        # AI can take multiple actions in a turn
        actions_taken = 0
        max_actions = 5  # Prevent infinite loops
        
        while actions_taken < max_actions:
            # Get AI move
            ai_action = self.ai_integration.get_ai_move(current_player.id, self.game_state)
            
            if not ai_action:
                print(f"🤖 AI {current_player.name} has no valid moves")
                break
            
            # If AI returns EndTurnAction, respect it
            if isinstance(ai_action, EndTurnAction):
                print(f"🤖 AI {current_player.name} chooses to end turn after {actions_taken} action(s)")
                break
            
            # Execute the action
            if isinstance(ai_action, AttackAction):
                from_territory = self.game_state.map.get_territory(ai_action.from_territory)
                to_territory = self.game_state.map.get_territory(ai_action.to_territory)
                
                print(f"🤖 AI attacks {to_territory.name} from {from_territory.name} with {ai_action.armies} armies (max)")
                
                # Create attack animation for AI move
                attack_anim = create_attack_animation(from_territory, to_territory, current_player.color)
                self.animation_manager.add_animation(attack_anim)
                
                success = self.ai_integration.execute_ai_action(ai_action, self.game_state, current_player.id)
                
                if success:
                    actions_taken += 1
                    
                    # Check for win condition
                    winner = self.game_state.check_win_condition()
                    if winner:
                        print(f"🏆 GAME OVER! {winner.name} WINS!")
                        return
                    
                    # Check if AI should take another action
                    if not self.ai_integration.should_ai_take_additional_action(current_player.id, self.game_state):
                        print(f"🤖 AI {current_player.name} decides to end turn after {actions_taken} action(s)")
                        break
                    else:
                        print(f"🤖 AI {current_player.name} decides to take another action...")
                else:
                    print(f"✗ AI action failed")
                    break
            
            elif isinstance(ai_action, ReinforceAction):
                from_territory = self.game_state.map.get_territory(ai_action.from_territory)
                to_territory = self.game_state.map.get_territory(ai_action.to_territory)
                
                print(f"🤖 AI reinforces {to_territory.name} from {from_territory.name} with {ai_action.armies} armies")
                
                # Create reinforcement animation for AI move
                reinforce_anim = create_reinforcement_animation(from_territory, to_territory, current_player.color)
                self.animation_manager.add_animation(reinforce_anim)
                
                success = self.ai_integration.execute_ai_action(ai_action, self.game_state, current_player.id)
                
                if success:
                    actions_taken += 1
                    
                    # Check if AI should take another action
                    if not self.ai_integration.should_ai_take_additional_action(current_player.id, self.game_state):
                        print(f"🤖 AI {current_player.name} decides to end turn after {actions_taken} action(s)")
                        break
                    else:
                        print(f"🤖 AI {current_player.name} decides to take another action...")
                else:
                    print(f"✗ AI reinforce action failed")
                    break
    
    def _restart_game(self) -> None:
        """Restart the game."""
        print("Restarting game...")
        self.game_state = GameState()
        self.map_selector = MapSelector()  # Reset map selector to default AI count
        self.selected_territory = None
        self.previous_action_source_territory = None
        self.previous_action_target_territory = None
        self.ai_turn_in_progress = False
    
    def _check_file_commands(self) -> None:
        """Check for file-based commands"""
        current_player = self.game_state.get_current_player()
        
        if not current_player:
            return
        
        # Determine which file to check
        if current_player.player_type == PlayerType.HUMAN:
            move_file = self.move_file
        else:
            move_file = self.ai_move_file
        
        # Check for move command
        action_choice = self._read_action_choice(move_file)
        
        if action_choice is not None:
            print(f"📁 File command received: Action {action_choice}")
            self._execute_file_action(action_choice, current_player)
            
            # Clear the file after reading
            self._clear_move_file(move_file)
        
        # Always dump current state
        self._dump_game_state()
    
    def _read_action_choice(self, filename: str) -> Optional[int]:
        """Read action choice from file"""
        try:
            with open(filename, 'r') as f:
                content = f.read().strip()
                if content:
                    return int(content)
        except (FileNotFoundError, ValueError, FileExistsError):
            pass
        return None
    
    def _execute_file_action(self, action_choice: int, player) -> None:
        """Execute action from file command"""
        # Generate available actions
        ai_state = self.ai_integration.state_converter.convert_to_ai_state(self.game_state)
        actions = self.ai_integration.action_generator.generate_actions(ai_state, player.id)
        
        if 0 <= action_choice < len(actions):
            selected_action = actions[action_choice]
            
            if isinstance(selected_action, AttackAction):
                from_territory = self.game_state.map.get_territory(selected_action.from_territory)
                to_territory = self.game_state.map.get_territory(selected_action.to_territory)
                print(f"📁 File command: Attack {to_territory.name} from {from_territory.name} with {selected_action.armies} armies")
            elif isinstance(selected_action, ReinforceAction):
                from_territory = self.game_state.map.get_territory(selected_action.from_territory)
                to_territory = self.game_state.map.get_territory(selected_action.to_territory)
                print(f"📁 File command: Reinforce {to_territory.name} from {from_territory.name} with {selected_action.armies} armies")
            
            # Execute the action
            success = self.ai_integration.execute_ai_action(selected_action, self.game_state, player.id)
            
            if success:
                print(f"✓ File command executed successfully")
                
                # Check for win condition
                winner = self.game_state.check_win_condition()
                if winner:
                    print(f"🏆 GAME OVER! {winner.name} WINS!")
                
                # End turn after successful action
                self._end_turn()
            else:
                print(f"✗ File command failed")
        else:
            print(f"✗ Invalid action choice: {action_choice}")
    
    def _dump_game_state(self) -> None:
        """Dump current game state to file"""
        current_player = self.game_state.get_current_player()
        
        if not current_player:
            return
        
        # Generate available actions
        ai_state = self.ai_integration.state_converter.convert_to_ai_state(self.game_state)
        actions = self.ai_integration.action_generator.generate_actions(ai_state, current_player.id)
        
        with open(self.state_file, 'w') as f:
            f.write(f"Turn: {self.game_state.turn_count}\n")
            f.write(f"Current Player: {current_player.name}\n")
            f.write(f"Phase: {self.game_state.phase.value}\n")
            f.write(f"Winner: {self.game_state.winner.name if self.game_state.winner else 'null'}\n\n")
            
            f.write("Territories:\n")
            for territory in self.game_state.map.get_all_territories():
                f.write(f"  {territory.name} ({territory.id}): {territory.armies} armies, owner: {territory.owner}\n")
            
            f.write("\nAvailable Actions:\n")
            for i, action in enumerate(actions):
                if isinstance(action, AttackAction):
                    from_territory = self.game_state.map.get_territory(action.from_territory)
                    to_territory = self.game_state.map.get_territory(action.to_territory)
                    f.write(f"  {i}: Attack {to_territory.name} from {from_territory.name} with {action.armies} armies\n")
                elif isinstance(action, ReinforceAction):
                    from_territory = self.game_state.map.get_territory(action.from_territory)
                    to_territory = self.game_state.map.get_territory(action.to_territory)
                    f.write(f"  {i}: Reinforce {to_territory.name} from {from_territory.name} with {action.armies} armies\n")
                elif isinstance(action, EndTurnAction):
                    f.write(f"  {i}: End turn\n")
    
    def _clear_move_file(self, filename: str) -> None:
        """Clear the move file after reading"""
        try:
            with open(filename, 'w') as f:
                f.write("")
        except FileNotFoundError:
            pass

    def _update_game(self) -> None:
        """Update game state."""
        current_time = pygame.time.get_ticks() / 1000.0
        
        # Update animations
        self.animation_manager.update(pygame.time.get_ticks())
        
        # Check for file commands every second (only during playing phase)
        if (self.game_state.phase == GamePhase.PLAYING and 
            self.file_control_enabled and 
            (current_time - self.last_file_check) >= self.file_check_interval):
            self._check_file_commands()
            self.last_file_check = current_time
        
        # Auto-trigger AI turns (only if no animations are playing)
        current_player = self.game_state.get_current_player()
        if (current_player and 
            current_player.player_type == PlayerType.AI and 
            self.game_state.phase == GamePhase.PLAYING and
            not self.ai_turn_in_progress and
            not self.animation_manager.is_playing()):
            # Automatically trigger AI turn
            self.ai_turn_in_progress = True
            self._trigger_ai_turn()
    
    def _render_game(self) -> None:
        """Render the current game state."""
        if self.game_state.phase == GamePhase.MAP_SELECTION:
            # Render map selector
            self.map_selector.render(self.renderer.screen)
        elif self.game_state.phase == GamePhase.MAP_EDITOR:
            # Render map editor
            if self.map_editor:
                self.map_editor.render()
        elif self.game_state.phase == GamePhase.PLAYING:
            # Render the game
            current_player = self.game_state.get_current_player()
            game_status = self.game_state.get_game_status()
            all_players = self.game_state.player_manager.get_all_players()
            ai_integration = self.ai_integration
            self.renderer.render_game(self.game_state.map, current_player, game_status, all_players, ai_integration)
            
            # Render animations on top - AFTER everything else
            self.animation_manager.render(self.renderer.screen, self.renderer)
        elif self.game_state.phase == GamePhase.GAME_OVER:
            # Render game over screen
            current_player = self.game_state.get_current_player()
            game_status = self.game_state.get_game_status()
            all_players = self.game_state.player_manager.get_all_players()
            ai_integration = self.ai_integration
            self.renderer.render_game(self.game_state.map, current_player, game_status, all_players, ai_integration)
            
            # Render animations on top - AFTER everything else
            self.animation_manager.render(self.renderer.screen, self.renderer)
    
    def start_map_editor(self) -> None:
        """Start the map editor."""
        self.map_editor = MapEditor()
        self.game_state.phase = GamePhase.MAP_EDITOR
    
    def _load_custom_scenario(self, scenario_filename: str) -> None:
        """Load a custom scenario and start the game."""
        print(f"Loading custom scenario: {scenario_filename}")
        
        # Load the custom map
        custom_map = self.map_selector.load_custom_map(scenario_filename)
        if custom_map:
            ai_count = self.map_selector.get_ai_player_count()
            
            # Set up the game with the custom map
            self.game_state.map = custom_map
            self.game_state.selected_map_type = None  # Custom map
            self.game_state.ai_player_count = ai_count
            self.game_state.phase = GamePhase.SETUP
            
            # Initialize game state for custom map (skip map creation)
            print("=== CUSTOM SCENARIO INITIALIZATION ===")
            print(f"Using custom map with {len(custom_map.get_all_territories())} territories")
            
            # Set up players
            print("Setting up players...")
            self.game_state.player_manager.setup_default_players(ai_count)
            players = self.game_state.player_manager.get_all_players()
            for player in players:
                print(f"  {player.name} ({player.player_type.value})")
            
            # Distribute territories randomly
            print("Distributing territories...")
            self.game_state._distribute_territories()
            
            # Set initial armies
            print("Setting initial armies...")
            self.game_state._set_initial_armies()
            
            # Set up AI integration
            self.ai_integration.setup_default_ai(ai_count)
            
            # Start the game
            self.game_state.phase = GamePhase.PLAYING
            self.game_state.turn_count = 1
            self.game_state.current_player_index = 0
            
            current_player = self.game_state.get_current_player()
            print(f"Game started! First player: {current_player.name}")
            print(f"Turn #{self.game_state.turn_count}")
            
            print(f"✓ Custom scenario '{scenario_filename}' loaded successfully!")
        else:
            print(f"✗ Failed to load custom scenario '{scenario_filename}'")


def main():
    """Main entry point for the game."""
    try:
        game = BattleGame()
        game.run()
    except KeyboardInterrupt:
        print("Game interrupted by user")
    except Exception as e:
        print(f"Game error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    main()