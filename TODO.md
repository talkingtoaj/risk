# Continent Bonuses and Army Distribution Implementation Plan

## Overview
Implement continent bonuses and automatic army distribution at the start of each turn, with AI integration for strategic continent control.

## Phase 1: Core Data Structures

### 1.1 Create Continent System
- [ ] Create `game/continent.py` with `Continent` dataclass
  - `id: str` - Unique continent identifier
  - `name: str` - Human-readable continent name
  - `territory_ids: List[str]` - List of territory IDs in this continent
  - `bonus_armies: int` - Army bonus for controlling entire continent
  - `color: Tuple[int, int, int]` - RGB color for visual representation
  - `strategic_value: float` - AI strategic importance (0.0-1.0)

### 1.2 Extend Map Class
- [ ] Add continent support to `game/map.py`:
  - `continents: Dict[str, Continent]` - Store continent definitions
  - `territory_to_continent: Dict[str, str]` - Map territory ID to continent ID
  - `get_continent(continent_id: str) -> Optional[Continent]`
  - `get_continent_for_territory(territory_id: str) -> Optional[Continent]`
  - `get_continents_by_owner(player_id: str) -> List[Continent]`
  - `is_continent_fully_controlled(continent_id: str, player_id: str) -> bool`

### 1.3 Define Continent Configurations
- [ ] **Simple Ring Map (6 territories)**:
  - North America: A, B, C (3 territories, +2 bonus, strategic_value: 0.6)
  - Europe: D, E, F (3 territories, +2 bonus, strategic_value: 0.6)
- [ ] **Cross Pattern Map (9 territories)**:
  - Asia: Center + 4 surrounding (5 territories, +3 bonus, strategic_value: 0.8)
  - Africa: 4 corner territories (4 territories, +2 bonus, strategic_value: 0.4)
- [ ] **Complex Network Map (12+ territories)**:
  - North: 4 territories (+2 bonus, strategic_value: 0.5)
  - South: 4 territories (+2 bonus, strategic_value: 0.5)
  - East: 4 territories (+2 bonus, strategic_value: 0.5)
  - West: 4 territories (+2 bonus, strategic_value: 0.5)

## Phase 2: Army Distribution System

### 2.1 Army Calculation Logic
- [ ] Create `game/army_calculator.py`:
  - `calculate_base_armies(territories_owned: int) -> int`
    - Formula: `max(3, territories_owned // 3)`
  - `calculate_continent_bonus(player_id: str, game_state) -> int`
    - Sum bonuses from fully controlled continents
  - `calculate_total_armies(player_id: str, game_state) -> int`
    - Base armies + continent bonuses

### 2.2 Random Army Distribution
- [ ] Create `game/army_distributor.py`:
  - `distribute_armies_randomly(player_id: str, total_armies: int, game_state) -> Dict[str, int]`
    - Randomly distribute armies among player's territories
    - Ensure each territory gets at least 1 army if possible
    - Return mapping of territory_id -> armies_added

### 2.3 Turn Management Integration
- [ ] Modify `GameState.next_turn()` in `game/game_state.py`:
  - Calculate armies for current player before moving to next
  - Distribute armies randomly
  - Log army distribution details
  - Add new phase: `ARMY_DISTRIBUTION` (for future manual distribution)

## Phase 3: AI Integration for Strategic Decision Making

### 3.1 Enhanced AI Interface
- [ ] Extend `game/ai_interface.py`:
  - Add `Continent` dataclass to AI interface
  - Add continent information to `GameState`:
    - `continents: Dict[str, Continent]`
    - `continent_ownership: Dict[str, str]` - continent_id -> owner_id
    - `continent_control_percentage: Dict[str, Dict[str, float]]` - continent_id -> player_id -> percentage

### 3.2 Strategic Value Calculation
- [ ] Create `game/ai_strategy.py`:
  - `calculate_continent_value(continent: Continent, player_id: str, game_state) -> float`
    - Consider: bonus armies, strategic position, completion percentage
  - `get_continent_attack_targets(player_id: str, game_state) -> List[Tuple[str, str, float]]`
    - Return: (continent_id, territory_id, strategic_value)
  - `should_prioritize_continent(continent_id: str, player_id: str, game_state) -> bool`
    - Determine if continent is worth prioritizing

## Phase 4: Visual Representation

### 4.1 Continent Border Rendering
- [ ] Modify `graphics/renderer.py`:
  - Add continent border rendering with distinct colors
  - Enhance territory rendering to show continent membership
  - Add visual indicators for continent bonuses
  - Render continent names on map

### 4.2 UI Enhancements
- [ ] Add continent information display:
  - Show which continents each player controls
  - Display continent bonus armies
  - Show total armies to be distributed
  - Highlight continent completion opportunities

