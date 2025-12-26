"""
Paragraph Loader Utility

Loads paragraphs from paragraphs.txt and classifies them by difficulty
based on character length.

Difficulty Classification:
- Easy: < 100 characters (short phrases/sentences)
- Medium: 100-300 characters (standard paragraphs)
- Hard: > 300 characters (long paragraphs)
"""

import os
from pathlib import Path
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)

# Difficulty thresholds based on character count
EASY_MAX_CHARS = 100
MEDIUM_MAX_CHARS = 300

# Path to paragraphs file (relative to project root)
PARAGRAPHS_FILE = Path(__file__).parent.parent.parent.parent / "paragraphs.txt"


def classify_difficulty(text: str) -> str:
    """
    Classify paragraph difficulty based on character length.
    
    Args:
        text: The paragraph text
        
    Returns:
        Difficulty level: 'easy', 'medium', or 'hard'
    """
    char_count = len(text)
    
    if char_count <= EASY_MAX_CHARS:
        return "easy"
    elif char_count <= MEDIUM_MAX_CHARS:
        return "medium"
    else:
        return "hard"


def load_paragraphs(file_path: Path = None) -> List[Tuple[str, str, int, int]]:
    """
    Load all paragraphs from the paragraphs.txt file.
    
    Args:
        file_path: Optional custom path to paragraphs file
        
    Returns:
        List of tuples: (text, difficulty, word_count, char_count)
    """
    path = file_path or PARAGRAPHS_FILE
    
    if not path.exists():
        logger.warning(f"Paragraphs file not found: {path}")
        return []
    
    paragraphs = []
    
    try:
        with open(path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                text = line.strip()
                
                # Skip empty lines
                if not text:
                    continue
                
                # Skip very short lines (less than 20 chars - likely stubs/headers)
                if len(text) < 20:
                    continue
                
                # Skip lines that are just Wikipedia stub notices
                if text.startswith("This ") and "stub" in text.lower():
                    continue
                
                # Calculate metrics
                char_count = len(text)
                word_count = len(text.split())
                difficulty = classify_difficulty(text)
                
                paragraphs.append((text, difficulty, word_count, char_count))
                
                # Log progress every 5000 paragraphs
                if line_num % 5000 == 0:
                    logger.info(f"Loaded {line_num} lines...")
    
    except Exception as e:
        logger.error(f"Error loading paragraphs: {e}")
        return []
    
    logger.info(f"Loaded {len(paragraphs)} valid paragraphs")
    return paragraphs


def get_difficulty_stats(paragraphs: List[Tuple[str, str, int, int]]) -> dict:
    """
    Get statistics about paragraph difficulty distribution.
    
    Args:
        paragraphs: List of paragraph tuples
        
    Returns:
        Dictionary with counts per difficulty level
    """
    stats = {"easy": 0, "medium": 0, "hard": 0, "total": len(paragraphs)}
    
    for _, difficulty, _, _ in paragraphs:
        stats[difficulty] += 1
    
    return stats


def get_sample_paragraphs(
    paragraphs: List[Tuple[str, str, int, int]], 
    difficulty: str = None,
    limit: int = 10
) -> List[Tuple[str, str, int, int]]:
    """
    Get a sample of paragraphs, optionally filtered by difficulty.
    
    Args:
        paragraphs: Full list of paragraphs
        difficulty: Optional filter ('easy', 'medium', 'hard')
        limit: Maximum number to return
        
    Returns:
        Sample list of paragraph tuples
    """
    import random
    
    if difficulty:
        filtered = [p for p in paragraphs if p[1] == difficulty]
    else:
        filtered = paragraphs
    
    if len(filtered) <= limit:
        return filtered
    
    return random.sample(filtered, limit)


# For testing
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    print("Loading paragraphs...")
    paragraphs = load_paragraphs()
    
    if paragraphs:
        stats = get_difficulty_stats(paragraphs)
        print(f"\n📊 Paragraph Statistics:")
        print(f"   Total: {stats['total']}")
        print(f"   Easy (≤{EASY_MAX_CHARS} chars): {stats['easy']}")
        print(f"   Medium ({EASY_MAX_CHARS+1}-{MEDIUM_MAX_CHARS} chars): {stats['medium']}")
        print(f"   Hard (>{MEDIUM_MAX_CHARS} chars): {stats['hard']}")
        
        print("\n📝 Sample Easy Paragraph:")
        easy = get_sample_paragraphs(paragraphs, "easy", 1)
        if easy:
            print(f"   '{easy[0][0][:80]}...'")
        
        print("\n📝 Sample Medium Paragraph:")
        medium = get_sample_paragraphs(paragraphs, "medium", 1)
        if medium:
            print(f"   '{medium[0][0][:80]}...'")
        
        print("\n📝 Sample Hard Paragraph:")
        hard = get_sample_paragraphs(paragraphs, "hard", 1)
        if hard:
            print(f"   '{hard[0][0][:80]}...'")
