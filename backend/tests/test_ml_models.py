"""
Unit tests for ML skill estimation models

Run with: pytest tests/test_ml_models.py -v
"""

import pytest
from app.ml import PerKeySkillModel, BigramDifficultyModel


class TestPerKeySkillModel:
    """Tests for the Bayesian per-key skill model"""
    
    def test_initialization(self):
        """Model should start with empty state"""
        model = PerKeySkillModel()
        assert len(model.key_skills) == 0
        assert model.get_overall_skill() == 0.5  # Neutral for no data
    
    def test_update_correct_keystroke(self):
        """Skill should increase after correct keystrokes"""
        model = PerKeySkillModel()
        
        # Record 10 correct keystrokes for 'a'
        for _ in range(10):
            model.update('a', correct=True, latency_ms=150)
        
        skill = model.get_skill('a')
        assert skill > 0.5, "Skill should be above neutral after correct keystrokes"
        
        # Check that key skill exists
        assert 'a' in model.key_skills
        assert model.key_skills['a'].n == 10
        assert model.key_skills['a'].alpha > 1.0  # Should have incremented
    
    def test_update_incorrect_keystroke(self):
        """Skill should decrease after errors"""
        model = PerKeySkillModel()
        
        # Record 10 incorrect keystrokes for 'b'
        for _ in range(10):
            model.update('b', correct=False, latency_ms=200)
        
        skill = model.get_skill('b')
        assert skill < 0.5, "Skill should be below neutral after errors"
        
        # Check beta parameter increased
        assert model.key_skills['b'].beta > 1.0
    
    def test_mixed_keystrokes(self):
        """Test realistic mix of correct and incorrect"""
        model = PerKeySkillModel()
        
        # 80% accuracy for 'c'
        for _ in range(8):
            model.update('c', correct=True, latency_ms=150)
        for _ in range(2):
            model.update('c', correct=False, latency_ms=200)
        
        skill = model.get_skill('c')
        accuracy = model.key_skills['c'].accuracy_score()
        
        # Accuracy should be around 0.8 (80%)
        # (8+1)/(8+1+2+1) = 9/12 = 0.75 due to Beta prior
        assert 0.7 < accuracy < 0.85
        assert skill > 0.5  # Overall skill positive
    
    def test_latency_tracking(self):
        """Latency statistics should update correctly"""
        model = PerKeySkillModel()
        
        latencies = [100, 150, 200, 250, 300]
        for lat in latencies:
            model.update('d', correct=True, latency_ms=lat)
        
        # Mean should be around 200
        mean = model.key_skills['d'].mu
        assert 180 < mean < 220, f"Mean latency {mean} not in expected range"
    
    def test_get_weakest_keys(self):
        """Weakest keys should be correctly identified"""
        model = PerKeySkillModel()
        
        # Create varied skill levels
        # 'a' - high skill (9/10 correct, fast)
        for _ in range(9):
            model.update('a', correct=True, latency_ms=100)
        model.update('a', correct=False, latency_ms=100)
        
        # 'z' - low skill (2/10 correct, slow)
        for _ in range(2):
            model.update('z', correct=True, latency_ms=300)
        for _ in range(8):
            model.update('z', correct=False, latency_ms=300)
        
        # 'x' - medium skill (5/10 correct)
        for _ in range(5):
            model.update('x', correct=True, latency_ms=200)
        for _ in range(5):
            model.update('x', correct=False, latency_ms=200)
        
        weakest = model.get_weakest_keys(n=3)
        weakest_keys = [key for key, _ in weakest]
        
        # 'z' should be weakest
        assert 'z' in weakest_keys
        assert weakest[0][0] == 'z', f"Expected 'z' to be weakest, got {weakest[0][0]}"
    
    def test_get_strongest_keys(self):
        """Strongest keys should be correctly identified"""
        model = PerKeySkillModel()
        
        # 'e' - very high skill
        for _ in range(19):
            model.update('e', correct=True, latency_ms=80)
        model.update('e', correct=False, latency_ms=80)
        
        # 't' - medium skill
        for _ in range(10):
            model.update('t', correct=True, latency_ms=150)
        for _ in range(10):
            model.update('t', correct=False, latency_ms=150)
        
        strongest = model.get_strongest_keys(n=2)
        strongest_keys = [key for key, _ in strongest]
        
        assert 'e' in strongest_keys
        assert strongest[0][0] == 'e', "Expected 'e' to be strongest"
    
    def test_serialization(self):
        """Model should serialize and deserialize correctly"""
        model = PerKeySkillModel()
        
        # Add some data
        for i in range(5):
            model.update('a', correct=True, latency_ms=100 + i * 10)
            model.update('b', correct=False, latency_ms=200)
        
        # Serialize
        data = model.to_dict()
        
        # Check structure
        assert "key_skills" in data
        assert "decay_factor" in data
        assert "a" in data["key_skills"]
        assert "b" in data["key_skills"]
        
        # Deserialize
        restored_model = PerKeySkillModel.from_dict(data)
        
        # Verify skills match
        assert abs(restored_model.get_skill('a') - model.get_skill('a')) < 0.001
        assert abs(restored_model.get_skill('b') - model.get_skill('b')) < 0.001
        assert restored_model.key_skills['a'].n == model.key_skills['a'].n
    
    def test_overall_skill_calculation(self):
        """Overall skill should be weighted average"""
        model = PerKeySkillModel()
        
        # Add data for multiple keys
        for _ in range(10):
            model.update('a', correct=True, latency_ms=100)
        for _ in range(10):
            model.update('b', correct=True, latency_ms=100)
        
        overall = model.get_overall_skill()
        assert 0.5 < overall <= 1.0, "Overall skill should be positive for good performance"
    
    def test_min_observations_filter(self):
        """Keys with too few observations should be excluded"""
        model = PerKeySkillModel()
        
        # 'a' - 10 observations (included)
        for _ in range(10):
            model.update('a', correct=True, latency_ms=100)
        
        # 'z' - 2 observations (should be excluded with min_observations=3)
        model.update('z', correct=False, latency_ms=300)
        model.update('z', correct=False, latency_ms=300)
        
        weakest = model.get_weakest_keys(n=10, min_observations=3)
        weakest_keys = [key for key, _ in weakest]
        
        assert 'a' in weakest_keys or len(weakest_keys) == 0
        assert 'z' not in weakest_keys, "'z' should be filtered out due to low observations"


class TestBigramDifficultyModel:
    """Tests for bigram difficulty tracking"""
    
    def test_initialization(self):
        """Model should start empty"""
        model = BigramDifficultyModel()
        assert len(model.bigram_stats) == 0
    
    def test_update_bigram(self):
        """Bigram stats should update correctly"""
        model = BigramDifficultyModel()
        
        model.update('t', 'h', correct=True, latency_ms=150)
        
        assert 'th' in model.bigram_stats
        assert model.bigram_stats['th'].total == 1
        assert model.bigram_stats['th'].correct == 1
    
    def test_difficulty_calculation(self):
        """High error rate should mean high difficulty"""
        model = BigramDifficultyModel()
        
        # 'qu' - hard (lots of errors)
        for _ in range(2):
            model.update('q', 'u', correct=True, latency_ms=300)
        for _ in range(8):
            model.update('q', 'u', correct=False, latency_ms=350)
        
        # 'th' - easy (mostly correct)
        for _ in range(9):
            model.update('t', 'h', correct=True, latency_ms=120)
        model.update('t', 'h', correct=False, latency_ms=120)
        
        qu_difficulty = model.get_difficulty('q', 'u')
        th_difficulty = model.get_difficulty('t', 'h')
        
        assert qu_difficulty > th_difficulty, "High error bigram should be harder"
        assert qu_difficulty > 0.5, "'qu' should be difficult"
        assert th_difficulty < 0.5, "'th' should be easy"
    
    def test_get_hardest_bigrams(self):
        """Should correctly identify hard bigrams"""
        model = BigramDifficultyModel()
        
        # Create three bigrams with different difficulties
        # 'xz' - very hard
        for _ in range(1):
            model.update('x', 'z', correct=True, latency_ms=400)
        for _ in range(9):
            model.update('x', 'z', correct=False, latency_ms=450)
        
        # 'he' - easy
        for _ in range(9):
            model.update('h', 'e', correct=True, latency_ms=100)
        model.update('h', 'e', correct=False, latency_ms=100)
        
        # 'ab' - medium
        for _ in range(5):
            model.update('a', 'b', correct=True, latency_ms=200)
        for _ in range(5):
            model.update('a', 'b', correct=False, latency_ms=200)
        
        hardest = model.get_hardest_bigrams(n=3)
        hardest_bigrams = [bigram for bigram, _ in hardest]
        
        assert 'xz' in hardest_bigrams
        assert hardest[0][0] == 'xz', f"Expected 'xz' to be hardest, got {hardest[0][0]}"
    
    def test_get_easiest_bigrams(self):
        """Should correctly identify easy bigrams"""
        model = BigramDifficultyModel()
        
        # 'th' - very easy (common pattern)
        for _ in range(15):
            model.update('t', 'h', correct=True, latency_ms=90)
        for _ in range(1):
            model.update('t', 'h', correct=False, latency_ms=90)
        
        # 'xq' - hard
        for _ in range(2):
            model.update('x', 'q', correct=True, latency_ms=350)
        for _ in range(8):
            model.update('x', 'q', correct=False, latency_ms=400)
        
        easiest = model.get_easiest_bigrams(n=2)
        easiest_bigrams = [bigram for bigram, _ in easiest]
        
        assert 'th' in easiest_bigrams
        assert easiest[0][0] == 'th', "Expected 'th' to be easiest"
    
    def test_serialization(self):
        """Bigram model should serialize/deserialize"""
        model = BigramDifficultyModel()
        
        # Add data
        for _ in range(5):
            model.update('a', 'b', correct=True, latency_ms=150)
            model.update('c', 'd', correct=False, latency_ms=250)
        
        # Serialize
        data = model.to_dict()
        
        assert "bigram_stats" in data
        assert "ab" in data["bigram_stats"]
        assert "cd" in data["bigram_stats"]
        
        # Deserialize
        restored = BigramDifficultyModel.from_dict(data)
        
        # Verify
        assert abs(restored.get_difficulty('a', 'b') - model.get_difficulty('a', 'b')) < 0.001
        assert restored.bigram_stats['ab'].total == model.bigram_stats['ab'].total
    
    def test_latency_component(self):
        """Slower bigrams should be slightly harder"""
        model = BigramDifficultyModel()
        
        # Same error rate, different latencies
        # 'ab' - fast
        for _ in range(5):
            model.update('a', 'b', correct=True, latency_ms=100)
        for _ in range(5):
            model.update('a', 'b', correct=False, latency_ms=100)
        
        # 'cd' - slow
        for _ in range(5):
            model.update('c', 'd', correct=True, latency_ms=400)
        for _ in range(5):
            model.update('c', 'd', correct=False, latency_ms=400)
        
        ab_difficulty = model.get_difficulty('a', 'b')
        cd_difficulty = model.get_difficulty('c', 'd')
        
        # 'cd' should be slightly harder due to latency
        assert cd_difficulty >= ab_difficulty, "Slower bigram should be at least as hard"


class TestModelIntegration:
    """Integration tests for both models working together"""
    
    def test_empty_models_can_be_serialized(self):
        """Empty models should serialize without error"""
        skill_model = PerKeySkillModel()
        bigram_model = BigramDifficultyModel()
        
        skill_data = skill_model.to_dict()
        bigram_data = bigram_model.to_dict()
        
        # Should not raise
        PerKeySkillModel.from_dict(skill_data)
        BigramDifficultyModel.from_dict(bigram_data)
    
    def test_realistic_typing_session(self):
        """Simulate a realistic typing session"""
        skill_model = PerKeySkillModel()
        bigram_model = BigramDifficultyModel()
        
        # Simulate typing "hello world" with some errors
        text = "hello world"
        prev_char = None
        
        for i, char in enumerate(text):
            # Simulate 90% accuracy
            correct = (i % 10) != 0  # Every 10th keystroke is wrong
            latency = 150 + (i % 3) * 50  # Vary latency
            
            skill_model.update(char, correct=correct, latency_ms=latency)
            
            if prev_char is not None:
                bigram_model.update(prev_char, char, correct=correct, latency_ms=latency)
            
            prev_char = char
        
        # Verify models have data
        assert len(skill_model.key_skills) > 0
        assert len(bigram_model.bigram_stats) > 0
        
        # Overall skill should be reasonable
        overall = skill_model.get_overall_skill()
        assert 0.4 < overall < 1.0, f"Overall skill {overall} seems unrealistic"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
