"""
Bayesian Skill Model for Per-Key Typing Proficiency

This module implements a Bayesian approach to estimating user skill for individual keys.
Uses Beta-Bernoulli conjugate prior for accuracy and tracks latency statistics.
"""

from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import math


@dataclass
class KeySkill:
    """Represents skill statistics for a single key"""
    alpha: float = 1.0  # Beta distribution parameter (successes + 1)
    beta: float = 1.0   # Beta distribution parameter (failures + 1)
    mu: float = 200.0   # Mean latency in ms
    sigma: float = 100.0  # Std dev of latency
    n: int = 0  # Number of observations
    
    def accuracy_score(self) -> float:
        """Get accuracy estimate (mean of Beta distribution)"""
        return self.alpha / (self.alpha + self.beta)
    
    def latency_score(self) -> float:
        """
        Get latency score (0-1, higher is better)
        Normalized using typical typing speed (200ms baseline)
        """
        if self.n == 0:
            return 0.5  # Neutral score for unobserved keys
        
        # Lower latency = higher score
        # Use sigmoid-like transformation
        baseline = 200.0  # Average typing latency in ms
        normalized = self.mu / baseline
        score = 1.0 / (1.0 + normalized)
        return max(0.0, min(1.0, score))
    
    def combined_skill(self) -> float:
        """
        Combined skill score (0-1) weighted by accuracy and speed
        Accuracy weighted higher (70%) than speed (30%)
        """
        if self.n == 0:
            return 0.5  # No data
        
        accuracy_weight = 0.7
        speed_weight = 0.3
        
        return (accuracy_weight * self.accuracy_score() + 
                speed_weight * self.latency_score())
    
    def confidence(self) -> float:
        """
        Confidence in estimate (0-1) based on number of observations
        Uses logarithmic scaling
        """
        if self.n == 0:
            return 0.0
        # log(n+1) / log(101) gives 0 at n=0, ~1 at n=100
        return min(1.0, math.log(self.n + 1) / math.log(101))


class PerKeySkillModel:
    """
    Bayesian model for tracking typing skill per key
    
    Uses Beta-Bernoulli conjugate prior for accuracy:
    - Prior: Beta(1, 1) = Uniform(0,1)
    - Update: correct -> α += 1, incorrect -> β += 1
    - Posterior mean = α / (α + β)
    
    Tracks latency with online mean/variance
    """
    
    def __init__(self):
        self.key_skills: Dict[str, KeySkill] = {}
        self.decay_factor: float = 0.95  # Favor recent observations
        
    def _get_or_create_key(self, key: str) -> KeySkill:
        """Get KeySkill for a character, creating if needed"""
        if key not in self.key_skills:
            self.key_skills[key] = KeySkill()
        return self.key_skills[key]
    
    def update(self, key: str, correct: bool, latency_ms: int):
        """
        Update skill estimate after observing a keystroke
        
        Args:
            key: Character that was typed
            correct: Whether it was typed correctly
            latency_ms: Time since last keystroke in milliseconds
        """
        skill = self._get_or_create_key(key)
        
        # Update Beta distribution for accuracy
        if correct:
            skill.alpha += 1.0
        else:
            skill.beta += 1.0
        
        # Update latency statistics (online algorithm)
        if latency_ms > 0:  # Ignore zero/negative latencies
            if skill.n == 0:
                # First observation
                skill.mu = float(latency_ms)
                skill.sigma = 50.0  # Initial uncertainty
            else:
                # Welford's online algorithm for mean and variance
                n = skill.n
                delta = latency_ms - skill.mu
                skill.mu += delta / (n + 1)
                
                # Update variance (simplified, using running average)
                delta2 = latency_ms - skill.mu
                skill.sigma = math.sqrt(
                    (n * skill.sigma**2 + delta * delta2) / (n + 1)
                )
        
        skill.n += 1
        
        # Apply decay to old observations (exponential forgetting)
        if skill.n > 10:  # Only after sufficient data
            skill.alpha = 1.0 + (skill.alpha - 1.0) * self.decay_factor
            skill.beta = 1.0 + (skill.beta - 1.0) * self.decay_factor
    
    def get_skill(self, key: str) -> float:
        """
        Get combined skill score (0-1) for a key
        
        Returns:
            Skill score where 1.0 = perfect, 0.0 = poor
            Returns 0.5 for unobserved keys
        """
        if key not in self.key_skills:
            return 0.5  # Neutral score for unknown keys
        
        return self.key_skills[key].combined_skill()
    
    def get_weakest_keys(self, n: int = 10, min_observations: int = 3) -> List[Tuple[str, float]]:
        """
        Return n keys with lowest skill scores
        
        Args:
            n: Number of keys to return
            min_observations: Minimum observations required to include key
            
        Returns:
            List of (key, skill_score) tuples, sorted by ascending skill
        """
        # Filter keys with sufficient data
        eligible_keys = [
            (key, skill.combined_skill())
            for key, skill in self.key_skills.items()
            if skill.n >= min_observations
        ]
        
        # Sort by skill (ascending = worst first)
        eligible_keys.sort(key=lambda x: x[1])
        
        return eligible_keys[:n]
    
    def get_strongest_keys(self, n: int = 10, min_observations: int = 3) -> List[Tuple[str, float]]:
        """Return n keys with highest skill scores"""
        eligible_keys = [
            (key, skill.combined_skill())
            for key, skill in self.key_skills.items()
            if skill.n >= min_observations
        ]
        
        # Sort by skill (descending = best first)
        eligible_keys.sort(key=lambda x: x[1], reverse=True)
        
        return eligible_keys[:n]
    
    def get_overall_skill(self) -> float:
        """
        Calculate overall typing skill (weighted average)
        
        Returns:
            Average skill score across all keys with observations
        """
        if not self.key_skills:
            return 0.5
        
        # Weight by confidence and number of observations
        total_weighted_skill = 0.0
        total_weight = 0.0
        
        for skill in self.key_skills.values():
            if skill.n > 0:
                weight = skill.confidence() * skill.n
                total_weighted_skill += skill.combined_skill() * weight
                total_weight += weight
        
        if total_weight == 0:
            return 0.5
        
        return total_weighted_skill / total_weight
    
    def to_dict(self) -> dict:
        """
        Serialize model to JSON-compatible dictionary
        
        Returns:
            Dict with all key skills and model parameters
        """
        return {
            "decay_factor": self.decay_factor,
            "key_skills": {
                key: {
                    "alpha": skill.alpha,
                    "beta": skill.beta,
                    "mu": skill.mu,
                    "sigma": skill.sigma,
                    "n": skill.n
                }
                for key, skill in self.key_skills.items()
            }
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "PerKeySkillModel":
        """
        Deserialize model from dictionary
        
        Args:
            data: Dictionary from to_dict()
            
        Returns:
            Reconstructed PerKeySkillModel instance
        """
        model = cls()
        model.decay_factor = data.get("decay_factor", 0.95)
        
        key_skills_data = data.get("key_skills", {})
        for key, skill_data in key_skills_data.items():
            model.key_skills[key] = KeySkill(
                alpha=skill_data.get("alpha", 1.0),
                beta=skill_data.get("beta", 1.0),
                mu=skill_data.get("mu", 200.0),
                sigma=skill_data.get("sigma", 100.0),
                n=skill_data.get("n", 0)
            )
        
        return model
