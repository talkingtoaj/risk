# Battle Game

A turn-based strategy game inspired by RISK, built with pygame and Python. Features an advanced AI interface system with file-based control for testing and debugging.

## Features

- **Map Selection**: Choose from 3 different map layouts before starting the game
- **Map Editor**: Create and edit custom maps with territories, connections, and continents
- **Graph-based map system**: Territories are represented as nodes with connections as edges
- **Turn-based gameplay**: Classic strategy game mechanics
- **Advanced AI system**: Clean, extensible AI interface with action-based interactions
- **File-based control**: Control the game via text files for testing and debugging
- **Hybrid interface**: Normal pygame controls + file override system
- **Simplified combat**: Always attack with maximum armies (up to 3)
- **Real-time state inspection**: Game state dumped to file every second
- **Auto-save maps**: Automatically save custom maps with unique filenames
- **Custom scenario browser**: Browse and select custom scenarios to play
- **Optimized pygame initialization**: Only initializes required subsystems (no audio warnings)

## Installation

1. Clone or download this repository
2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install pygame pytest
   ```

## Running the Game

```bash
source venv/bin/activate
python main.py
```

## Game Controls

### Map Selection
When the game starts, you'll see a map selection screen with 2 buttons:
- **Press 1**: Select Simple Ring map (6 territories, easy)
- **Press 2**: Select Cross Pattern map (9 territories, medium)  
- **Press 3**: Select Complex Network map (12 territories, hard)
- **Press 4**: Browse custom scenarios
- **Press 6**: Open Map Editor to create custom maps
- **Click**: Click on any map option to select it
- **+/-**: Adjust AI player count (1-4)
- **Escape**: Exit the game

### Map Editor
The Map Editor allows you to create and edit custom maps:
- **Add Territory**: Click anywhere on the canvas to add a new territory
- **Remove Territory**: Click on a territory to remove it
- **Add Edge**: Click on two territories to connect them
- **Rename Territory**: Click on a territory to rename it
- **Add to Continent**: Assign territories to continents for bonus armies
- **Remove from Continent**: Remove territories from continents
- **Save Map**: Click the Save button to automatically save your custom map with a unique filename
- **Back**: Return to map selection screen

### Custom Scenario Browser
The scenario browser allows you to select and play custom maps:
- **Browse Scenarios**: Click to open the scenario browser
- **Select Scenario**: Click on any scenario file to select it
- **Load Scenario**: Click "Load Scenario" or press Enter to start the game with the selected scenario
- **Back**: Return to map selection screen
- **ESC**: Return to map selection screen

**Scenario Browser Controls:**
- **Mouse Click**: Select scenario files
- **Enter**: Start game with selected scenario
- **ESC**: Return to map selection

**Map Editor Controls:**
- **1-6**: Switch between different editing modes
- **+/-**: Switch between continents
- **Escape**: Cancel current operation
- **Delete**: Remove selected territory

### Pygame Controls (During Game)
- **Left Click**: Select territories and attack
- **Space**: End turn (or trigger AI move)
- **R**: Restart game (returns to map selection)
- **F**: Toggle file control on/off
- **Escape**: Quit game

### File-Based Controls
The game can also be controlled via text files for testing and debugging:

- **`game_state.txt`**: Auto-generated file showing current game state and available actions
- **`player_move.txt`**: Write action number to control human player
- **`ai_move.txt`**: Write action number to control AI player

**File Control Process:**
1. Game updates `game_state.txt` every second with current state
2. Write an action number (0, 1, 2, etc.) to the appropriate move file
3. Game detects the file change within 1 second and executes the action
4. Move file is automatically cleared after reading
5. File commands override pygame input when present

## How to Play

1. **Map Selection**: Choose your battlefield from 3 different map layouts
2. **Objective**: Conquer all territories on the map
3. **Turn Structure**: 
   - Select a territory you own (must have 2+ armies)
   - Click on an adjacent enemy territory to attack
   - Attack with maximum armies (up to 3, simplified combat)
   - End your turn with Space
4. **Combat**: Dice-based system determines casualties
5. **Victory**: Own all territories to win

## Map Types

- **Simple Ring**: 6 territories in a circular pattern. Perfect for beginners.
- **Cross Pattern**: 9 territories with a central hub. Strategic positioning is key.
- **Complex Network**: 12 territories with intricate connections. For experienced players.

## AI Interface System

The game features a sophisticated AI interface designed for easy AI development and testing:

### Core Components

- **`ai_interface.py`**: Clean data structures for AI communication
- **`action_generator.py`**: Generates all valid actions for AI agents
- **`random_ai.py`**: Random AI with 70% chance of additional actions
- **`ai_integration.py`**: Integrates AI system with game engine
- **`action_executor.py`**: Executes AI actions on game state

### AI Agent Protocol

```python
class AIAgent(Protocol):
    agent_id: str
    agent_name: str
    
    def get_move(self, game_state: GameState) -> Action:
        """Get the next move for this AI agent"""
        ...
    
    def on_action_result(self, result: ActionResult) -> None:
        """Called after an action is executed (optional)"""
        ...
```

### Action Types

- **`AttackAction`**: Attack enemy territory with maximum armies
- **`ReinforceAction`**: Move armies between own territories (future)
- **`EndTurnAction`**: End the current turn

### Game State Format

The AI receives complete game state information:
- Territory ownership and army counts
- Map connections
- Available actions
- Current phase and turn information

## Project Structure

```
battle/
├── main.py                    # Game entry point with file control
├── game/
│   ├── game_state.py          # Core game logic
│   ├── map.py                # Graph-based map system with multiple layouts
│   ├── map_selector.py       # Map selection UI and logic
│   ├── map_editor.py         # Map editor main class
│   ├── map_editor_state.py   # Map editor state management
│   ├── map_editor_handler.py # Map editor interaction handling
│   ├── map_serializer.py     # Save/load maps as JSON
│   ├── player.py             # Player management
│   ├── ai.py                 # Legacy AI system
│   ├── ai_interface.py       # New AI interface data structures
│   ├── action_generator.py   # Generates valid actions for AI
│   ├── random_ai.py          # Random AI implementation
│   ├── ai_integration.py     # AI system integration
│   ├── action_executor.py    # Executes AI actions
│   └── game_state_converter.py # Converts game state for AI
├── graphics/
│   ├── renderer.py           # Pygame rendering
│   ├── map_editor_renderer.py # Map editor rendering
│   ├── map_editor_toolbar.py # Map editor toolbar UI
│   ├── save_dialog.py        # Save map dialog
│   ├── editor_ui.py          # Map editor UI components
│   └── assets/               # Images, sounds (future)
├── scenarios/                # Saved custom maps
├── tests/
│   └── test_basic.py         # Unit tests
├── game_state.txt            # Auto-generated game state
├── player_move.txt           # Human player move input
└── ai_move.txt              # AI player move input
```

## Running Tests

```bash
source venv/bin/activate
python -m pytest tests/ -v
```

## Current Status

✅ **Phase 1 Complete**: Core Foundation
- Pygame environment setup
- Graph-based map system
- Basic game state management
- Random AI implementation
- Simple rendering system
- Unit tests

✅ **Phase 2 Complete**: Advanced AI System
- Clean AI interface with immutable data structures
- Action-based AI interaction system
- Random AI with multiple actions per turn
- File-based control system for testing
- Real-time game state inspection
- Hybrid pygame + file control interface

✅ **Phase 3 Complete**: Map Selection System
- Map selector UI with 3 different map layouts
- Simple Ring, Cross Pattern, and Complex Network maps
- Keyboard and mouse controls for map selection
- Visual map previews in selection screen
- Seamless integration with existing game flow

✅ **Phase 4 Complete**: Map Editor System
- Full-featured map editor with visual interface
- Add/remove territories and connections
- Territory renaming functionality
- Continent assignment system
- Save/load custom maps as JSON files
- Intuitive toolbar with mode switching
- Real-time visual feedback and status display

✅ **Phase 5 Complete**: Performance Optimization
- Optimized pygame initialization (only required subsystems)
- Eliminated ALSA audio warnings in headless environments
- Cleaner startup process with faster initialization

## Next Steps

The game now has a solid foundation with advanced AI capabilities and map variety. Future enhancements could include:

- **Strategic AI**: More sophisticated AI strategies beyond random moves
- **Reinforce phase**: Army movement between territories
- **Better graphics**: Animations, better territory visualization
- **Sound effects**: Combat sounds, UI feedback
- **More map layouts**: Additional map configurations
- **Game state persistence**: Save/load game progress
- **Multiplayer over network**: Online multiplayer support
- **Tournament mode**: AI vs AI competitions

## Testing and Debugging

### File-Based Testing

The file control system makes it easy to test and debug the game:

1. **Start the game**: `python main.py`
2. **Monitor game state**: Watch `game_state.txt` for real-time updates
3. **Control players**: Write action numbers to `player_move.txt` or `ai_move.txt`
4. **Test scenarios**: Create specific game situations by controlling both players

### Example Testing Session

```bash
# Terminal 1: Run the game
python main.py

# Terminal 2: Monitor game state
watch -n 1 cat game_state.txt

# Terminal 3: Control human player
echo "0" > player_move.txt  # Execute first available action

# Terminal 4: Control AI player  
echo "1" > ai_move.txt      # Execute second available action
```

### AI Development

The clean AI interface makes it easy to develop new AI strategies:

```python
class MyAI:
    agent_id: str = "my_ai"
    agent_name: str = "My Custom AI"
    
    def get_move(self, game_state: GameState) -> Action:
        # Analyze game state
        territories = game_state.get_player_territories(self.agent_id)
        
        # Make strategic decision
        if self.should_attack(game_state):
            return self.choose_best_attack(game_state)
        else:
            return EndTurnAction()
    
    def on_action_result(self, result: ActionResult) -> None:
        # Learn from results
        pass
```
