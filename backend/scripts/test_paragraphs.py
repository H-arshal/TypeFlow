"""
Test script for paragraph loader
"""
import sys
sys.path.insert(0, 'app')

from utils.paragraph_loader import load_paragraphs, get_difficulty_stats

print("Loading paragraphs...")
paragraphs = load_paragraphs()

if paragraphs:
    stats = get_difficulty_stats(paragraphs)
    print(f"\n📊 Paragraph Statistics:")
    print(f"   Total: {stats['total']}")
    print(f"   Easy (≤100 chars): {stats['easy']}")
    print(f"   Medium (101-300 chars): {stats['medium']}")
    print(f"   Hard (>300 chars): {stats['hard']}")
    
    # Show samples
    print("\n📝 Sample paragraphs:")
    for p in paragraphs[:3]:
        text, diff, words, chars = p
        print(f"   [{diff}] {text[:60]}... ({chars} chars)")
else:
    print("No paragraphs loaded!")
