"""
Bigram Difficulty Model for Character Transitions

Tracks the difficulty of typing consecutive character pairs (bigrams).
Useful for identifying problematic transitions like 'qu', 'xz', etc.
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass
import math


@dataclass
class BigramStats:
    """Statistics for a character pair transition"""
    correct: int = 0  # Number of correct transitions
    total: int = 0    # Total transitions observed
    total_latency: float = 0.0  # Sum of latencies for avg calculation
    
    def error_rate(self) -> float:
        """Get error rate (0-1) for this bigram"""
        if self.total == 0:
            return 0.5  # Unknown
        return 1.0 - (self.correct / self.total)
    
    def avg_latency(self) -> float:
        """Get average latency in ms"""
        if self.total == 0:
            return 0.0
        return self.total_latency / self.total
    
    def difficulty_score(self) -> float:
        """
        Combined difficulty score (0-1, higher = harder)
        
        Combines error rate (70%) and normalized latency (30%)
        """
        if self.total == 0:
            return 0.5  # No data
        
        error_component = self.error_rate()
        
        # Normalize latency: 200ms baseline, higher is harder
        baseline_latency = 200.0
        latency_component = min(1.0, self.avg_latency() / (baseline_latency * 2))
        
        # Weight error rate more heavily
        return 0.7 * error_component + 0.3 * latency_component


class BigramDifficultyModel:
    """
    Tracks difficulty of typing consecutive character pairs
    
    Examples:
    - Easy bigrams: 'th', 'he', 'an' (common, same hand)
    - Hard bigrams: 'qz', 'xj', 'kp' (rare, awkward finger movements)
    """
    
    def __init__(self):
        self.bigram_stats: Dict[str, BigramStats] = {}
    
    @staticmethod
    def _make_bigram_key(prev_char: str, curr_char: str) -> str:
        """Create consistent bigram key"""
        return f"{prev_char}{curr_char}"
    
    def update(self, prev_char: str, curr_char: str, correct: bool, latency_ms: int):
        """
        Update bigram statistics after observing a transition
        
        Args:
            prev_char: Previous character typed
            curr_char: Current character typed
            correct: Whether curr_char was typed correctly
            latency_ms: Time between prev_char and curr_char
        """
        bigram_key = self._make_bigram_key(prev_char, curr_char)
        
        if bigram_key not in self.bigram_stats:
            self.bigram_stats[bigram_key] = BigramStats()
        
        stats = self.bigram_stats[bigram_key]
        stats.total += 1
        
        if correct:
            stats.correct += 1
        
        if latency_ms > 0:
            stats.total_latency += latency_ms
    
    def get_difficulty(self, prev_char: str, curr_char: str) -> float:
        """
        Get difficulty score (0-1) for a character pair
        
        Returns:
            Difficulty score where 1.0 = very hard, 0.0 = very easy
            Returns 0.5 for unobserved bigrams
        """
        bigram_key = self._make_bigram_key(prev_char, curr_char)
        
        if bigram_key not in self.bigram_stats:
            return 0.5  # Unknown
        
        return self.bigram_stats[bigram_key].difficulty_score()
    
    def get_hardest_bigrams(
        self, 
        n: int = 10, 
        min_observations: int = 3
    ) -> List[Tuple[str, float]]:
        """
        Return n most difficult character transitions
        
        Args:
            n: Number of bigrams to return
            min_observations: Minimum observations to include
            
        Returns:
            List of (bigram, difficulty_score) sorted by descending difficulty
        """
        eligible = [
            (bigram, stats.difficulty_score())
            for bigram, stats in self.bigram_stats.items()
            if stats.total >= min_observations
        ]
        
        # Sort by difficulty (descending = hardest first)
        eligible.sort(key=lambda x: x[1], reverse=True)
        
        return eligible[:n]
    
    def get_easiest_bigrams(
        self, 
        n: int = 10, 
        min_observations: int = 3
    ) -> List[Tuple[str, float]]:
        """Return n easiest character transitions"""
        eligible = [
            (bigram, stats.difficulty_score())
            for bigram, stats in self.bigram_stats.items()
            if stats.total >= min_observations
        ]
        
        # Sort by difficulty (ascending = easiest first)
        eligible.sort(key=lambda x: x[1])
        
        return eligible[:n]
    
    def to_dict(self) -> dict:
        """
        Serialize model to JSON-compatible dictionary
        
        Returns:
            Dict with all bigram statistics
        """
        return {
            "bigram_stats": {
                bigram: {
                    "correct": stats.correct,
                    "total": stats.total,
                    "total_latency": stats.total_latency
                }
                for bigram, stats in self.bigram_stats.items()
            }
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "BigramDifficultyModel":
        """
        Deserialize model from dictionary
        
        Args:
            data: Dictionary from to_dict()
            
        Returns:
            Reconstructed BigramDifficultyModel instance
        """
        model = cls()
        
        bigram_stats_data = data.get("bigram_stats", {})
        for bigram, stats_data in bigram_stats_data.items():
            model.bigram_stats[bigram] = BigramStats(
                correct=stats_data.get("correct", 0),
                total=stats_data.get("total", 0),
                total_latency=stats_data.get("total_latency", 0.0)
            )
        
        return model
