"""
Strategic AI for RISK Game

This module implements a strategic AI that uses probability calculations
to make informed decisions about attacks and reinforcements.
"""

from typing import List, Tuple, Optional, Dict, Any
import random
from dataclasses import dataclass

from .ai_interface import GameState, Territory, Action, AttackAction, ReinforceAction, EndTurnAction, ActionResult
from .ai_strategy import calculate_continent_value, get_continent_attack_targets
from .combat_probability_lookup import get_attack_win_probability, get_battle_statistics


@dataclass
class MoveScore:
    """Represents a scored move with details"""
    action: Action
    score: float
    move_type: str  # "attack" or "reinforcement"
    details: Dict[str, Any]


def score_attack_move(from_territory: Territory, to_territory: Territory, game_state: GameState) -> MoveScore:
    """
    Score an attack move based on win probability and strategic value.
    
    Args:
        from_territory: Territory attacking from
        to_territory: Territory attacking to
        game_state: Current game state
        
    Returns:
        MoveScore with detailed scoring breakdown
    """
    # Calculate armies (attacker must leave 1 behind)
    attacker_armies = from_territory.armies - 1
    defender_armies = to_territory.armies
    
    # Get win probability
    win_prob = get_attack_win_probability(attacker_armies, defender_armies)
    
    # Calculate territory strategic value
    territory_value = 0.0
    continent_bonus = 0.0
    
    # Get continent information
    if to_territory.continent_id:
        continent = game_state.get_continent_for_territory(to_territory.id)
        if continent:
            territory_value = calculate_continent_value(continent, from_territory.owner_id, game_state)
            
            # Continent completion bonus
            control_percentage = game_state.get_continent_control_percentage(continent.id, from_territory.owner_id)
            if control_percentage > 0.5:  # More than half controlled
                continent_bonus = (control_percentage - 0.5) * 0.2  # Up to 0.2 bonus for near completion
    
    # Calculate composite score
    win_prob_weight = 0.5
    territory_weight = 0.3
    continent_weight = 0.2
    
    base_score = (win_prob * win_prob_weight + 
                  territory_value * territory_weight + 
                  continent_bonus * continent_weight)
    
    # Apply penalty for risky attacks
    risk_penalty = 0.0
    if win_prob < 0.3:
        risk_penalty = -0.3
    
    final_score = base_score + risk_penalty
    
    # Create action
    action = AttackAction(from_territory.id, to_territory.id, attacker_armies)
    
    # Create details for debug output
    details = {
        "attacker_armies": attacker_armies,
        "defender_armies": defender_armies,
        "win_probability": win_prob,
        "territory_value": territory_value,
        "continent_bonus": continent_bonus,
        "risk_penalty": risk_penalty,
        "base_score": base_score,
        "final_score": final_score
    }
    
    return MoveScore(action, final_score, "attack", details)


def score_reinforcement_move(from_territory: Territory, to_territory: Territory, 
                           move_amount: int, game_state: GameState) -> MoveScore:
    """
    Score a reinforcement move based on change in loss probability.
    
    Args:
        from_territory: Territory moving from
        to_territory: Territory moving to
        move_amount: Number of armies to move
        game_state: Current game state
        
    Returns:
        MoveScore with detailed scoring breakdown
    """
    # Find largest adjacent enemy territories
    source_enemy = find_largest_adjacent_enemy(from_territory, game_state)
    target_enemy = find_largest_adjacent_enemy(to_territory, game_state)
    
    # Calculate loss probabilities before move
    source_loss_start = 0.0
    target_loss_start = 0.0
    
    if source_enemy:
        source_loss_start = 1.0 - get_attack_win_probability(source_enemy.armies, from_territory.armies)
    
    if target_enemy:
        target_loss_start = 1.0 - get_attack_win_probability(target_enemy.armies, to_territory.armies)
    
    # Calculate loss probabilities after move
    source_loss_end = 0.0
    target_loss_end = 0.0
    
    if source_enemy:
        source_loss_end = 1.0 - get_attack_win_probability(source_enemy.armies, from_territory.armies - move_amount)
    
    if target_enemy:
        target_loss_end = 1.0 - get_attack_win_probability(target_enemy.armies, to_territory.armies + move_amount)
    
    # Calculate total improvement
    total_loss_start = source_loss_start + target_loss_start
    total_loss_end = source_loss_end + target_loss_end
    score = total_loss_start - total_loss_end  # Positive = improvement
    
    # Create action
    action = ReinforceAction(from_territory.id, to_territory.id, move_amount)
    
    # Create details for debug output
    details = {
        "move_amount": move_amount,
        "source_enemy_armies": source_enemy.armies if source_enemy else 0,
        "target_enemy_armies": target_enemy.armies if target_enemy else 0,
        "source_loss_start": source_loss_start,
        "source_loss_end": source_loss_end,
        "target_loss_start": target_loss_start,
        "target_loss_end": target_loss_end,
        "total_loss_start": total_loss_start,
        "total_loss_end": total_loss_end,
        "improvement": score
    }
    
    return MoveScore(action, score, "reinforcement", details)


def find_largest_adjacent_enemy(territory: Territory, game_state: GameState) -> Optional[Territory]:
    """
    Find the largest adjacent enemy territory.
    
    Args:
        territory: Territory to check around
        game_state: Current game state
        
    Returns:
        Largest adjacent enemy territory, or None if none found
    """
    largest_enemy = None
    largest_armies = 0
    
    for neighbor_id in territory.connected_territories:
        neighbor = game_state.territories.get(neighbor_id)
        if neighbor and neighbor.owner_id != territory.owner_id:
            if neighbor.armies > largest_armies:
                largest_armies = neighbor.armies
                largest_enemy = neighbor
    
    return largest_enemy


class StrategicAI:
    """
    Strategic AI that uses probability calculations to make informed decisions.
    Follows the same interface as RandomAI.
    """
    agent_id: str = "strategic_ai"
    agent_name: str = "Strategic AI"
    personality_type: str = "strategic"
    
    def __init__(self, additional_action_chance: float = 0.9, debug: bool = True):
        """
        Initialize Strategic AI.
        
        Args:
            additional_action_chance: Probability of taking additional actions
            debug: Whether to print debug information
        """
        self.additional_action_chance = additional_action_chance
        self.debug = debug
    
    def get_move(self, game_state: GameState) -> Action:
        """
        Get the best move based on probability calculations.
        
        Args:
            game_state: Current game state
            
        Returns:
            Best scoring action, or EndTurnAction if no good moves
        """
        current_player_id = game_state.current_player_id
        
        # Get all possible moves
        attack_moves = self._get_all_attack_moves(game_state, current_player_id)
        reinforcement_moves = self._get_all_reinforcement_moves(game_state, current_player_id)
        
        # Score all moves
        all_scores = []
        
        # Score attack moves
        for from_terr, to_terr in attack_moves:
            score = score_attack_move(from_terr, to_terr, game_state)
            all_scores.append(score)
        
        # Score reinforcement moves
        for from_terr, to_terr, move_amount in reinforcement_moves:
            score = score_reinforcement_move(from_terr, to_terr, move_amount, game_state)
            all_scores.append(score)
        
        # Sort by score (highest first)
        all_scores.sort(key=lambda x: x.score, reverse=True)
        
        # Debug output
        if self.debug:
            print(f"Found {len(attack_moves)} attack moves and {len(reinforcement_moves)} reinforcement moves")
            if all_scores:
                self._print_move_scores(all_scores[:5])  # Top 5 moves
            else:
                print("No moves found!")
        
        # Choose best move if score is above threshold
        if all_scores and all_scores[0].score > 0.05:  # Lower threshold for more aggressive play
            return all_scores[0].action
        
        # No good moves available
        return EndTurnAction()
    
    def should_take_additional_action(self, game_state: GameState) -> bool:
        """
        Determine if AI should take additional actions.
        
        Args:
            game_state: Current game state
            
        Returns:
            True if should take additional action
        """
        # Check if there are good moves available
        current_player_id = game_state.current_player_id
        attack_moves = self._get_all_attack_moves(game_state, current_player_id)
        
        if attack_moves:
            # Score the best attack move
            best_attack = None
            best_score = -1.0
            
            for from_terr, to_terr in attack_moves:
                score = score_attack_move(from_terr, to_terr, game_state)
                if score.score > best_score:
                    best_score = score.score
                    best_attack = score
            
            # Debug output for turn ending decision
            if self.debug:
                print(f"\n🤖 {self.agent_name} Turn Ending Decision:")
                print(f"  Best move score: {best_score:.3f}")
                print(f"  Threshold: 0.2 (lowered from 0.3)")
                print(f"  Additional action chance: {self.additional_action_chance:.1%}")
                
                if best_attack:
                    details = best_attack.details
                    win_prob = details['win_probability']
                    print(f"  Best move: {best_attack.action.from_territory} → {best_attack.action.to_territory}")
                    print(f"    Win probability: {win_prob:.3f}")
                    print(f"    Territory value: {details['territory_value']:.3f}")
                    print(f"    Continent bonus: {details['continent_bonus']:.3f}")
                    print(f"    Risk penalty: {details['risk_penalty']:.3f}")
                    
                    # Determine if we should continue based on win probability
                    if win_prob >= 0.95:  # 95%+ win chance
                        print(f"  Decision: CERTAIN CONTINUE (win prob ≥ 95%)")
                        return True
                    elif best_score > 0.2:
                        random_chance = random.random()
                        will_continue = random_chance < self.additional_action_chance
                        print(f"  Random roll: {random_chance:.3f} {'<' if will_continue else '>='} {self.additional_action_chance:.3f}")
                        print(f"  Decision: {'Continue attacking' if will_continue else 'End turn'}")
                        return will_continue
                    else:
                        print(f"  Decision: End turn (score too low)")
                        return False
                else:
                    print(f"  Decision: End turn (no good moves)")
                    return False
            
            # Take additional action logic
            if best_attack:
                details = best_attack.details
                win_prob = details['win_probability']
                
                # CERTAIN continuation for very high win probability
                if win_prob >= 0.95:  # 95%+ win chance
                    return True
                
                # Random continuation for decent moves
                if best_score > 0.2:  # Lowered from 0.3 to be more aggressive
                    return random.random() < self.additional_action_chance
            
            return False
        
        if self.debug:
            print(f"\n🤖 {self.agent_name} Turn Ending Decision:")
            print(f"  No attack moves available - ending turn")
        
        return False
    
    def on_action_result(self, result: ActionResult) -> None:
        """Called after an action is executed"""
        if result.success:
            if self.debug:
                print(f"🤖 {self.agent_name} action successful: {result.message}")
        else:
            if self.debug:
                print(f"🤖 {self.agent_name} action failed: {result.message}")
    
    def _get_all_attack_moves(self, game_state: GameState, player_id: str) -> List[Tuple[Territory, Territory]]:
        """Get all possible attack moves for a player."""
        moves = []
        
        player_territories = game_state.get_player_territories(player_id)
        if self.debug:
            print(f"Player {player_id} has {len(player_territories)} territories")
            for terr in player_territories:
                print(f"  {terr.name}: {terr.armies} armies, can_attack={terr.can_attack}")
        
        for territory in player_territories:
            if territory.can_attack:
                for neighbor_id in territory.connected_territories:
                    neighbor = game_state.territories.get(neighbor_id)
                    if neighbor and neighbor.owner_id != player_id:
                        moves.append((territory, neighbor))
                        if self.debug:
                            print(f"    Can attack {neighbor.name} ({neighbor.armies} armies)")
        
        return moves
    
    def _get_all_reinforcement_moves(self, game_state: GameState, player_id: str) -> List[Tuple[Territory, Territory, int]]:
        """Get all possible reinforcement moves for a player."""
        moves = []
        
        for territory_id in game_state.get_player_territories(player_id):
            territory = game_state.territories.get(territory_id)
            if territory and territory.armies > 1:  # Can move at least 1 army
                for neighbor_id in territory.connected_territories:
                    neighbor = game_state.territories.get(neighbor_id)
                    if neighbor and neighbor.owner_id == player_id:
                        # Try different move amounts
                        max_move = territory.armies - 1  # Leave 1 behind
                        for move_amount in range(1, min(max_move + 1, 4)):  # Try 1-3 armies
                            moves.append((territory, neighbor, move_amount))
        
        return moves
    
    def _print_move_scores(self, scores: List[MoveScore]) -> None:
        """Print debug information about move scores."""
        print(f"\n=== {self.agent_name} Move Analysis ===")
        
        for i, score in enumerate(scores, 1):
            action = score.action
            print(f"\nMove #{i}: {score.move_type.upper()} - Score: {score.score:.3f}")
            
            if score.move_type == "attack":
                print(f"  Action: Attack {action.from_territory} → {action.to_territory}")
                details = score.details
                print(f"  Armies: {details['attacker_armies']}v{details['defender_armies']}")
                print(f"  Win Probability: {details['win_probability']:.3f}")
                print(f"  Territory Value: {details['territory_value']:.3f}")
                print(f"  Continent Bonus: {details['continent_bonus']:.3f}")
                if details['risk_penalty'] != 0:
                    print(f"  Risk Penalty: {details['risk_penalty']:.3f}")
            
            elif score.move_type == "reinforcement":
                print(f"  Action: Reinforce {action.from_territory} → {action.to_territory} ({action.move_amount} armies)")
                details = score.details
                print(f"  Move Amount: {details['move_amount']}")
                print(f"  Source Loss: {details['source_loss_start']:.3f} → {details['source_loss_end']:.3f}")
                print(f"  Target Loss: {details['target_loss_start']:.3f} → {details['target_loss_end']:.3f}")
                print(f"  Total Improvement: {details['improvement']:.3f}")
        
        print("=" * 40)


if __name__ == "__main__":
    # Test the strategic AI
    print("Strategic AI Module Loaded Successfully")
    print("Available functions:")
    print("- score_attack_move()")
    print("- score_reinforcement_move()")
    print("- StrategicAI class")
