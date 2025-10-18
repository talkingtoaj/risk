# Battle Game - Project Plan

## Overview
A turn-based strategy game inspired by RISK, built with pygame and Python. Players compete to conquer territories on a map represented as nodes and edges.

## Core Architecture Decisions

### Platform & Interface
- **Pygame**: Desktop game with full graphics control
- **Turn-based gameplay**: Classic strategy game mechanics
- **Local multiplayer**: Pass-and-play or AI opponents

### Game Mechanics
- **Map representation**: Graph-based (nodes = territories, edges = connections)
- **Turn structure**: Classic RISK-style gameplay
- **Victory conditions**: Territory conquest objectives
- **No campaign mode**: Focus on individual matches

### AI Implementation
- **AI class**: Modular design for different AI strategies
- **Initial AI**: Random move selection (simple baseline)
- **Future expansion**: Rule-based and ML AI options

## Technical Stack
- **Language**: Python 3.12+
- **Graphics**: Pygame
- **Game Logic**: Pure Python
- **Data Structures**: Graph representation for map

## Development Phases

### Phase 1: Core Foundation
- [ ] Set up pygame project structure
- [ ] Implement basic game window and rendering
- [ ] Create graph data structure for map representation
- [ ] Design territory and connection system
- [ ] Implement basic game state management

### Phase 2: Game Logic
- [ ] Implement turn-based game flow
- [ ] Create player management system
- [ ] Implement territory ownership mechanics
- [ ] Add basic movement and attack rules
- [ ] Create win/lose condition checking

### Phase 3: AI System
- [ ] Design AI class architecture
- [ ] Implement random move AI
- [ ] Create AI decision-making interface
- [ ] Add AI player support to game flow
- [ ] Test AI vs human gameplay

### Phase 4: User Interface
- [ ] Design territory visualization
- [ ] Implement click-to-select territories
- [ ] Add move/attack action buttons
- [ ] Create game state display (armies, territories)
- [ ] Add turn indicator and player info

### Phase 5: Polish & Features
- [ ] Add game setup (player count, AI difficulty)
- [ ] Implement save/load functionality
- [ ] Add visual feedback for actions
- [ ] Create game over screen
- [ ] Add sound effects and animations

## File Structure (Proposed)
```
battle/
├── main.py              # Game entry point
├── game/
│   ├── __init__.py
│   ├── game_state.py    # Core game logic
│   ├── map.py          # Graph-based map system
│   ├── player.py       # Player management
│   └── ai.py           # AI system
├── graphics/
│   ├── __init__.py
│   ├── renderer.py     # Pygame rendering
│   ├── ui.py          # User interface
│   └── assets/         # Images, sounds
└── tests/
    ├── test_game_state.py
    ├── test_map.py
    └── test_ai.py
```

## Key Design Principles
- **Modularity**: Separate concerns (game logic, graphics, AI)
- **Extensibility**: Easy to add new AI strategies
- **Simplicity**: Start simple, iterate and improve
- **Graph-based**: Flexible map system for different layouts

## Next Steps
1. Set up pygame development environment
2. Create basic project structure
3. Implement graph data structure for map
4. Build minimal playable prototype
