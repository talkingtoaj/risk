# Map Generator/Editor Implementation Plan

## Overview
We want to add a map generator/editor mode that allows users to create custom maps for the Risk game. This will integrate with the existing map selection system and allow saved maps to be loaded as scenarios.

## Current Codebase Analysis

### Existing Structure
- **Main entry**: `main.py` - Main game loop with BattleGame class
- **Map system**: `game/map.py` - Graph-based map with Territory and Map classes
- **Map selection**: `game/map_selector.py` - UI for selecting pre-built maps
- **Renderer**: `graphics/renderer.py` - Pygame rendering (800x780 screen)
- **Continents**: `game/continent.py` - Continent dataclass with colors, bonuses
- **Game phases**: GamePhase enum in `game/game_state.py`

### Key Data Structures
```python
@dataclass
class Territory:
    id: str
    name: str
    x: int  # Screen position
    y: int  # Screen position
    armies: int = 0
    owner: Optional[str] = None

@dataclass
class Continent:
    id: str
    name: str
    territory_ids: List[str]
    bonus_armies: int
    color: Tuple[int, int, int]  # RGB
    strategic_value: float
```

### Current Constants
- Screen: **800x1000** (increased from 800x780 for better editing space)
- Territory radius: 30px (from renderer.py)
- Collision check: 1.5x radius = 45px
- Used for both **map editor AND game rendering**

## Implementation Plan

### Phase 1: Data Structures & Core Map Editor State

**1.1 Create Map Editor Enums & State** (`game/map_editor_state.py`)
```python
class EditorMode(Enum):
    ADD_TERRITORY = "add_territory"
    REMOVE_TERRITORY = "remove_territory"
    ADD_EDGE = "add_edge"
    RENAME_TERRITORY = "rename_territory"  # NEW: Icon with letter 'A'
    ADD_CONTINENT_TERRITORY = "add_continent_territory"
    REMOVE_CONTINENT_TERRITORY = "remove_continent_territory"

class MapEditorState:
    - current_mode: EditorMode
    - selected_territory_for_edge: Optional[str]  # For edge creation
    - renaming_territory: Optional[str]  # For rename mode
    - current_continent_index: int (0-9)
    - working_map: Map  # The map being edited
    - continent_colors: List[Tuple[int,int,int]]  # 10 predefined colors
    - next_territory_id: int  # For auto-generating territory IDs
```

**1.2 Create Map Serialization** (`game/map_serializer.py`)
```python
class MapSerializer:
    def serialize_map(map: Map) -> Dict:
        """Convert Map to JSON-serializable dict"""
        return {
            "territories": [
                {
                    "id": t.id,
                    "name": t.name,
                    "x": t.x,
                    "y": t.y
                } for t in territories
            ],
            "connections": [
                [t1_id, t2_id] for each edge
            ],
            "continents": [
                {
                    "id": c.id,
                    "name": c.name,
                    "territory_ids": [...],
                    "bonus_armies": int,
                    "color": [r, g, b],
                    "strategic_value": float
                } for each continent
            ]
        }
    
    def deserialize_map(data: Dict) -> Map:
        """Create Map from JSON dict"""
        # Reconstruct territories, connections, continents
```

**1.3 Create scenarios directory structure**
```
/scenarios/
    default_simple_ring.json
    default_cross_pattern.json
    default_complex_network.json
    (user-created maps here)
```

### Phase 2: Map Editor UI Components

**2.1 Create Tool Button Class** (`graphics/editor_ui.py`)
```python
class EditorToolButton:
    - mode: EditorMode
    - icon_renderer: Callable  # Function to draw the icon
    - rect: pygame.Rect
    - is_selected: bool
    
    def render(screen)
    def is_clicked(pos) -> bool
```

**2.2 Create Map Editor Toolbar** (`graphics/map_editor_toolbar.py`)
```python
class MapEditorToolbar:
    TOOLS = [
        (EditorMode.ADD_TERRITORY, draw_add_territory_icon),
        (EditorMode.REMOVE_TERRITORY, draw_remove_territory_icon),
        (EditorMode.ADD_EDGE, draw_add_edge_icon),
        (EditorMode.RENAME_TERRITORY, draw_rename_icon),  # NEW: Icon with 'A'
        (EditorMode.ADD_CONTINENT_TERRITORY, draw_add_continent_icon),
        (EditorMode.REMOVE_CONTINENT_TERRITORY, draw_remove_continent_icon),
    ]
    
    - buttons: List[EditorToolButton]
    - continent_plus_button: Button
    - continent_minus_button: Button
    - save_button: Button
    - back_button: Button
    - name_textbox: Optional[NameTextbox]  # For territory renaming
    
    def render(screen, current_mode, current_continent_color)
    def handle_click(pos) -> Optional[EditorMode | str]  # Returns mode or action
```

**2.3 Create Status Display** (part of toolbar)
```python
def get_status_text(mode: EditorMode, state: MapEditorState) -> str:
    # Returns status like:
    # "Mode: Add Territory - Click anywhere to add"
    # "Mode: Add Edge - Select start territory"
    # "Mode: Add Edge - Select end territory"
    # "Mode: Rename Territory - Click a territory to rename"  # NEW
```

**2.4 Create Save Dialog** (`graphics/save_dialog.py`)
```python
class SaveMapDialog:
    - input_text: str
    - rect: pygame.Rect (centered)
    - active: bool
    
    def render(screen)
    def handle_event(event) -> Optional[str]  # Returns filename or None
```

**2.5 Create Name Textbox UI Component** (`graphics/name_textbox.py`)
```python
class NameTextbox:
    - text: str  # Current input
    - territory_id: str  # Which territory being renamed
    - rect: pygame.Rect (centered over territory)
    - active: bool
    
    def render(screen)
    def handle_event(event) -> Optional[Tuple[str, str]]  # Returns (territory_id, new_name) or None
```

### Phase 3: Map Editor Logic

**3.1 Create Editor Handler** (`game/map_editor_handler.py`)
```python
class MapEditorHandler:
    def __init__(state: MapEditorState):
        self.state = state
    
    def handle_canvas_click(pos: Tuple[int, int]) -> bool:
        """Handle click on main canvas based on current mode"""
        if mode == ADD_TERRITORY:
            return self._try_add_territory(pos)
        elif mode == REMOVE_TERRITORY:
            return self._try_remove_territory(pos)
        elif mode == ADD_EDGE:
            return self._handle_edge_click(pos)
        elif mode == RENAME_TERRITORY:  # NEW
            return self._try_rename_territory(pos)
        elif mode == ADD_CONTINENT_TERRITORY:
            return self._try_add_territory_to_continent(pos)
        elif mode == REMOVE_CONTINENT_TERRITORY:
            return self._try_remove_territory_from_continent(pos)
    
    def _try_add_territory(pos) -> bool:
        # Check collision with existing territories (1.5x radius)
        # If valid, add territory with auto-generated ID and name
    
    def _try_remove_territory(pos) -> bool:
        # Check if click hits a territory
        # Remove territory and all its connections
        # Remove from any continents
    
    def _handle_edge_click(pos) -> bool:
        # Two-step process with state tracking
        # Step 1: Select start territory (show yellow ring)
        # Step 2: Select end territory (validate & create edge)
    
    def _validate_edge(start_id, end_id) -> bool:
        # Check: not same territory
        # Check: edge doesn't exist already
        # Check: line doesn't pass through another territory's radius
    
    def _line_intersects_territory(line_start, line_end, territory) -> bool:
        # Calculate distance from territory center to line segment
```

**3.2 Create Collision Detection Utilities**
```python
def territories_collide(pos: Tuple[int,int], territories: List[Territory], 
                       collision_radius: float = 45.0) -> bool:
    """Check if position collides with any territory"""

def line_intersects_territories(start_pos, end_pos, territories: List[Territory],
                               exclude_ids: Set[str]) -> bool:
    """Check if line segment intersects any territory"""
```

### Phase 4: Map Editor Renderer

**4.1 Extend Renderer** (`graphics/map_editor_renderer.py`)
```python
class MapEditorRenderer:
    def __init__(renderer: Renderer):
        self.base_renderer = renderer
        self.toolbar_height = 80
        self.canvas_y_offset = 80
    
    def render_editor(state: MapEditorState, toolbar: MapEditorToolbar):
        """Render full editor view"""
        # Clear screen
        # Render toolbar at top
        # Render status text below toolbar
        # Render map (territories, connections)
        # Render special highlights (yellow ring for edge mode)
        # Render continent overlay (subtle colored regions)
    
    def render_territory_in_editor(territory, continent_color, is_selected):
        """Render territory with editor-specific styling"""
        # Draw territory circle (neutral color in editor)
        # Draw continent color border if assigned
        # Draw yellow ring if selected for edge
        # Draw territory ID/name
    
    def render_edge_preview(start_pos, current_mouse_pos, is_valid):
        """Draw temporary line while creating edge"""
        # Dotted line from start to mouse
        # Green if valid, red if invalid
```

### Phase 5: Map Editor Main Loop

**5.1 Add MAP_EDITOR Phase** (modify `game/game_state.py`)
```python
class GamePhase(Enum):
    MAP_SELECTION = "map_selection"
    MAP_EDITOR = "map_editor"  # NEW
    SETUP = "setup"
    PLAYING = "playing"
    GAME_OVER = "game_over"
```

**5.2 Create Map Editor Manager** (`game/map_editor.py`)
```python
class MapEditor:
    def __init__(self):
        self.state = MapEditorState()
        self.handler = MapEditorHandler(self.state)
        self.toolbar = MapEditorToolbar()
        self.renderer = MapEditorRenderer(Renderer())
        self.save_dialog: Optional[SaveMapDialog] = None
    
    def handle_event(event) -> Optional[str]:
        """Returns 'back' if user exits to map selection"""
        # Handle toolbar clicks
        # Handle canvas clicks
        # Handle save dialog input
        # Handle keyboard shortcuts (Esc, Delete, etc.)
    
    def render(screen):
        self.renderer.render_editor(self.state, self.toolbar)
        if self.save_dialog:
            self.save_dialog.render(screen)
    
    def save_map(filename: str) -> bool:
        """Save current map to scenarios folder"""
        # Validate map (connected graph, etc.)
        # Serialize to JSON
        # Write to scenarios/{filename}.json
```

**5.3 Integrate with Main Loop** (modify `main.py`)
```python
class BattleGame:
    def __init__(self):
        # ... existing init ...
        self.map_editor: Optional[MapEditor] = None
    
    def _handle_events(self):
        # ... existing event handling ...
        elif self.game_state.phase == GamePhase.MAP_EDITOR:
            result = self.map_editor.handle_event(event)
            if result == 'back':
                self.game_state.phase = GamePhase.MAP_SELECTION
                self.map_editor = None
    
    def _render_game(self):
        # ... existing rendering ...
        elif self.game_state.phase == GamePhase.MAP_EDITOR:
            self.map_editor.render(self.renderer.screen)
```

### Phase 6: Map Selector Integration

**6.1 Add "Map Editor" Button** (modify `game/map_selector.py`)
```python
class MapSelector:
    def __init__(self):
        # ... existing init ...
        self.editor_button_rect = pygame.Rect(...)  # Below AI selector
        self.custom_map_rects = []  # For loaded custom maps
    
    def load_custom_maps(self) -> List[str]:
        """Scan scenarios/ folder for .json files"""
        # Return list of custom map filenames
    
    def render(self, screen):
        # ... existing rendering ...
        # Render "Create New Map" button
        # Render list of custom maps below default maps
```

**6.2 Add Custom Map Loading**
```python
def load_custom_map(filename: str, game_state: GameState):
    """Load a custom map from JSON file"""
    # Read scenarios/{filename}
    # Use MapSerializer.deserialize_map()
    # Set up game with custom map
```

### Phase 7: Validation & Polish

**7.1 Map Validation** (`game/map_validator.py`)
```python
class MapValidator:
    def validate_map(map: Map) -> Tuple[bool, List[str]]:
        """Returns (is_valid, list_of_errors)"""
        errors = []
        
        # Must have at least 4 territories
        # Graph must be fully connected (BFS/DFS check)
        # All territories must have IDs and names
        # All territories must be in screen bounds
        # Continents must reference valid territories
        # No duplicate territory IDs
        
        return len(errors) == 0, errors
```

**7.2 Visual Feedback**
- Hover effects on toolbar buttons
- Visual feedback for invalid operations
- Confirmation before clearing map
- Warning if map is invalid before saving
- Preview territory names on hover

**7.3 Keyboard Shortcuts**
- 1-5: Select modes directly
- +/-: Change continent
- Delete: Remove selected territory
- Ctrl+S: Save map
- Esc: Cancel current operation / Back to map selection

### Phase 8: Default Map Export

**8.1 Export Existing Maps** (one-time script)
```python
# Create script: scripts/export_default_maps.py
def export_default_maps():
    """Save built-in maps as JSON files"""
    for map_type in MapType:
        map = Map()
        map.create_map(map_type)
        serializer.save_map(map, f"scenarios/default_{map_type.value}.json")
```

## File Structure Summary

### New Files to Create:
1. `game/map_editor_state.py` - Editor state and enums
2. `game/map_editor_handler.py` - Click handling & editing logic
3. `game/map_editor.py` - Main editor class
4. `game/map_serializer.py` - JSON save/load
5. `game/map_validator.py` - Validation logic
6. `graphics/map_editor_toolbar.py` - Toolbar UI
7. `graphics/map_editor_renderer.py` - Editor rendering
8. `graphics/save_dialog.py` - Save dialog popup
9. `graphics/editor_ui.py` - UI components (buttons, etc.)
10. `scenarios/` - New directory for map files
11. `scripts/export_default_maps.py` - One-time export script

### Files to Modify:
1. `game/game_state.py` - Add MAP_EDITOR phase
2. `game/map_selector.py` - Add editor button & custom map list
3. `main.py` - Add editor handling in main loop
4. `game/map.py` - Possibly add helper methods

## Implementation Order

**Sprint 1: Foundation**
1. Create MapEditorState enum and class
2. Create MapSerializer (save/load JSON)
3. Export default maps to JSON
4. Test serialization roundtrip

**Sprint 2: Core Editor Logic**
5. Create MapEditorHandler with territory add/remove
6. Create collision detection utilities
7. Create edge creation logic with validation
8. Unit tests for core logic

**Sprint 3: UI Components**
9. Create EditorToolButton and MapEditorToolbar
10. Create SaveMapDialog
11. Create MapEditorRenderer
12. Test rendering in isolation

**Sprint 4: Integration**
13. Create MapEditor main class
14. Add MAP_EDITOR phase to game
15. Integrate with main loop
16. Add keyboard shortcuts

**Sprint 5: Map Selector Integration**
17. Modify MapSelector to show editor button
18. Add custom map loading
19. Test full flow: create → save → load → play

**Sprint 6: Continents & Polish**
20. Add continent management UI
21. Add continent assignment logic
22. Add map validation
23. Add visual polish & feedback
24. Comprehensive testing

## Testing Strategy

**Unit Tests:**
- Collision detection
- Edge validation
- Map serialization/deserialization
- Map validation logic

**Integration Tests:**
- Create map → save → load → verify
- All editor modes work correctly
- Map plays correctly in game

**Manual Testing:**
- UI/UX flow
- Visual appearance
- Edge cases (empty map, single territory, etc.)

## Estimated Complexity

- **Phase 1-2**: Medium (data structures, serialization)
- **Phase 3**: High (editor logic, validation)
- **Phase 4**: Medium (rendering)
- **Phase 5**: Low (integration)
- **Phase 6**: Low (map selector)
- **Phase 7-8**: Low (polish)

**Total estimated LOC**: ~1500-2000 lines

## Design Decisions - CONFIRMED ✓

1. **Territory naming**: 
   - Auto-generated names: T1, T2, T3, ... by default
   - NEW EDITOR MODE: "Rename Territory" with 'A' icon
   - Clicking a territory opens textbox with current name pre-populated
   - Supports renaming for customization

2. **Continent naming**: 
   - Use simple format: C1, C2, C3, ... (no rename UI for now)
   - Suffices for MVP functionality

3. **Screen space**: 
   - **Increased from 800x780 to 800x1000**
   - Used for **both** map editor AND game rendering
   - Provides more vertical space for map editing and gameplay

4. **Undo/Redo**: 
   - **NOT included** in MVP (deferred to future)

5. **Grid snap**: 
   - **NOT included** in MVP (deferred to future)

