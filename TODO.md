# ANIMATION IMPLEMENTATION PLAN

## Overview
This plan outlines the implementation of attack and reinforcement animations for the Risk game. The animations will be time-based, non-blocking, and rendered at 60 FPS.

## Current Architecture Analysis

### Key Files and Components:
- **`main.py`**: Contains `BattleGame` class with game loop running at 60 FPS
  - `_execute_attack()`: Hook point for attack animations (line ~217)
  - `_execute_reinforcement()`: Hook point for reinforcement animations (line ~261)
  - `_render_game()`: Calls renderer (line ~656)
  - `run()`: Main game loop with `clock.tick(60)` (line ~52-73)

- **`graphics/renderer.py`**: Handles all pygame rendering
  - `render_game()`: Main render method (line ~44)
  - `_render_territories()`: Renders territory circles with radius 30 (line ~75)
  - `_render_connections()`: Renders edges between territories (line ~59)
  - Territory circles: radius = 30px
  - Edge lines: width = 2px

- **`game/player.py`**: Player data with RGB color tuples
  - Human player: (255, 0, 0) - Red
  - AI colors: Blue, Green, Yellow, Purple

- **`game/map.py`**: Territory data with x, y positions

## Animation Requirements

### Attack Animation (Total: 0.7 seconds)
1. **Source Expand Black** (0.2s): Black circle expands from 0 to territory radius (30px) in source territory
2. **Source Recolor** (0.1s): Player color circle expands from 0 to 30px in source territory
3. **Traveling Dot** (0.2s): Small circle (6px diameter = 3x edge width) travels along edge from source to target
4. **Target Flash** (0.2s): Target territory flashes black twice (4 state changes: black → normal → black → normal)

### Reinforcement Animation (Total: 0.2 seconds)
1. **Traveling Dot** (0.2s): Small circle (6px diameter) travels along edge from source to target

## Design Approach

### 1. Animation System Architecture

Create a new file: **`graphics/animation_manager.py`**

```python
class Animation:
    """Base class for animations"""
    - start_time: int (milliseconds)
    - duration: int (milliseconds)
    - is_finished() -> bool
    - update(current_time: int) -> None
    - render(screen: pygame.Surface, renderer: Renderer) -> None

class CircleExpandAnimation(Animation):
    """Expanding circle animation"""
    - center: (x, y)
    - max_radius: float
    - color: (r, g, b)
    - Interpolates radius from 0 to max_radius over duration

class TravelingDotAnimation(Animation):
    """Dot traveling along edge"""
    - start_pos: (x, y)
    - end_pos: (x, y)
    - radius: int
    - color: (r, g, b)
    - Interpolates position from start to end using linear interpolation

class FlashAnimation(Animation):
    """Territory flashing animation"""
    - territory_id: str
    - flash_count: int (2 = 4 state changes)
    - Alternates between black and normal rendering

class SequenceAnimation(Animation):
    """Runs animations in sequence"""
    - animations: List[Animation]
    - Plays animations one after another

class AnimationManager:
    """Manages all active animations"""
    - active_animations: List[Animation]
    - pending_animations: Queue[Animation]
    - add_animation(animation: Animation)
    - update(current_time: int)
    - render(screen: pygame.Surface, renderer: Renderer)
    - is_playing() -> bool  # True if any animation active
    - clear()
```

### 2. Integration Points

**In `main.py` - BattleGame class:**

1. Add to `__init__()`:
   ```python
   from graphics.animation_manager import AnimationManager
   self.animation_manager = AnimationManager()
   ```

2. Modify `_execute_attack()` (after line 235):
   ```python
   # Before calling self.game_state.attack()
   # Create attack animation sequence
   attack_anim = self._create_attack_animation(
       from_territory, to_territory, current_player
   )
   self.animation_manager.add_animation(attack_anim)
   ```

3. Modify `_execute_reinforcement()` (after line 283):
   ```python
   # Before executing the move
   # Create reinforcement animation
   reinforce_anim = self._create_reinforcement_animation(
       from_territory, to_territory, current_player
   )
   self.animation_manager.add_animation(reinforce_anim)
   ```

4. Modify `_update_game()` (around line 635):
   ```python
   # Update animations
   current_time = pygame.time.get_ticks()
   self.animation_manager.update(current_time)
   ```

5. Modify `_render_game()` (after line 669):
   ```python
   # Render animations on top
   self.animation_manager.render(
       self.renderer.screen, self.renderer
   )
   ```

6. Add helper methods:
   ```python
   def _create_attack_animation(self, from_terr, to_terr, player) -> Animation
   def _create_reinforcement_animation(self, from_terr, to_terr, player) -> Animation
   ```

**In `graphics/renderer.py`:**

1. Add helper methods for animation rendering:
   ```python
   def render_circle_at(self, pos, radius, color, width=0)
   def render_territory_flash(self, territory, is_black: bool)
   ```

### 3. Animation Timing Details

All timing uses `pygame.time.get_ticks()` which returns milliseconds since pygame init.

**Attack Animation Sequence:**
- Animation 1: CircleExpandAnimation (black, 200ms)
- Animation 2: CircleExpandAnimation (player color, 100ms)  
- Animation 3: TravelingDotAnimation (player color, 200ms)
- Animation 4: FlashAnimation (2 flashes, 200ms total = 50ms per state)

**Reinforcement Animation:**
- Animation: TravelingDotAnimation (player color, 200ms)

### 4. Implementation Steps

**Phase 1: Core Animation System**
1. Create `graphics/animation_manager.py`
   - Implement `Animation` base class
   - Implement `AnimationManager` class
   
2. Create `graphics/animations.py`
   - Implement `CircleExpandAnimation`
   - Implement `TravelingDotAnimation`
   - Implement `FlashAnimation`
   - Implement `SequenceAnimation`

**Phase 2: Integration**
3. Modify `main.py`:
   - Add `AnimationManager` to `BattleGame.__init__()`
   - Add animation updates in `_update_game()`
   - Add animation rendering in `_render_game()`
   - Add `_create_attack_animation()` helper
   - Add `_create_reinforcement_animation()` helper
   - Hook animations into `_execute_attack()`
   - Hook animations into `_execute_reinforcement()`

4. Extend `graphics/renderer.py`:
   - Add `render_circle_at()` helper method
   - Add `render_territory_flash()` helper method
   - Add `get_player_color()` method to retrieve player colors

**Phase 3: Synchronization**
5. Handle game state changes during animations:
   - Option A: Block game actions while animation plays (simplest)
   - Option B: Queue actions and execute after animation (preferred)
   - Modify click handlers to check `animation_manager.is_playing()`

6. Handle AI turns during animations:
   - Prevent AI from acting while animation plays
   - Add check in `_trigger_ai_turn()`

**Phase 4: Polish**
7. Test with various scenarios:
   - Human vs AI attacks
   - AI vs AI attacks  
   - Reinforcement moves
   - Rapid successive actions
   - Map editor compatibility

8. Fine-tune timing and visual appeal:
   - Adjust animation speeds if needed
   - Ensure smooth interpolation
   - Handle edge cases (overlapping animations, etc.)

## Technical Details

### Interpolation Math
For smooth animations, use linear interpolation:

```python
progress = (current_time - start_time) / duration  # 0.0 to 1.0
value = start_value + (end_value - start_value) * progress
```

For traveling dot:
```python
x = start_x + (end_x - start_x) * progress
y = start_y + (end_y - start_y) * progress
```

### Rendering Order
1. Background
2. Connections (edges)
3. Territories
4. UI
5. **Animations** (on top of everything)
6. pygame.display.flip()

### Color Constants
- Black: (0, 0, 0)
- Dot radius: 6 pixels (3x edge width of 2px)
- Territory radius: 30 pixels (from renderer.territory_radius)

## Files to Create/Modify

### New Files:
- `graphics/animation_manager.py` (~150 lines)
- `graphics/animations.py` (~250 lines)

### Modified Files:
- `main.py` (~50 lines added/modified)
- `graphics/renderer.py` (~30 lines added)

### Testing:
- Create `tests/test_animations.py` for unit tests
- Test animation timing, interpolation, sequencing

## Risk Mitigation

1. **Performance**: Animations run at 60 FPS, minimal computation (just interpolation)
2. **Thread Safety**: All animation code runs in main game loop (single-threaded)
3. **State Consistency**: Game state updates happen BEFORE animation starts
4. **User Experience**: Animations are short (0.2-0.7s) to keep game responsive

## Success Criteria

- [ ] Attack animation plays for all attacks (human and AI)
- [ ] Reinforcement animation plays for all reinforcements
- [ ] Animations are smooth (no jitter)
- [ ] Animations don't block game indefinitely
- [ ] Multiple animations can be queued
- [ ] Game remains playable at 60 FPS during animations
- [ ] Code is well-structured and maintainable

---

## ORIGINAL REQUIREMENTS (for reference):

Attack animation: The starting territory, let us draw a circle within the territory circle of black which expands to the radius of the territory. This takes around 0.2 seconds. Then we draw a circle of the player's color which expands to the radius recoloring it the player's color, this takes around 0.1 sec. Then we have a tiny circle 3x the width of the edge line width, which travels from the source end of the edge to the target end of the edge. This circle should be the player's color. This should take 0.2 sec. Then finally, we flash the target territory twice (ie draw it all black, then draw it the original way, then black again, then the original way), this should take 0.2 sec.

Reinforcement animation: For this, we have the animation of a dot moving along the edge, but nothing else.
