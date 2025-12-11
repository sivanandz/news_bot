"""
Unit tests for sentiment analyzer
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sentiment_analyzer import SentimentAnalyzer


def test_positive_sentiment():
    """Test positive sentiment detection"""
    analyzer = SentimentAnalyzer()
    
    test_cases = [
        ("Stock rallies 10% on strong earnings", "Company posts record profits"),
        ("Reliance shares surge on bullish outlook", "Investors optimistic"),
        ("Adani stocks rally as growth continues", "Strong quarterly results"),
    ]
    
    for title, content in test_cases:
        result = analyzer.analyze(title, content)
        assert result.label == 'POSITIVE', f"Expected POSITIVE for: {title}"
        assert result.score > 0.05, f"Expected positive score for: {title}"
        print(f"✓ POSITIVE: {title[:50]} (score: {result.score:.2f})")


def test_negative_sentiment():
    """Test negative sentiment detection"""
    analyzer = SentimentAnalyzer()
    
    test_cases = [
        ("Company faces fraud allegations", "Regulatory investigation launched"),
        ("Stocks crash amid market turmoil", "Investors panic as losses mount"),
        ("Firm reports massive losses", "Quarterly results disappoint"),
    ]
    
    for title, content in test_cases:
        result = analyzer.analyze(title, content)
        assert result.label == 'NEGATIVE', f"Expected NEGATIVE for: {title}"
        assert result.score < -0.05, f"Expected negative score for: {title}"
        print(f"✓ NEGATIVE: {title[:50]} (score: {result.score:.2f})")


def test_neutral_sentiment():
    """Test neutral sentiment detection"""
    analyzer = SentimentAnalyzer()
    
    test_cases = [
        ("Company holds annual general meeting", "Shareholders attend AGM"),
        ("Quarterly results announced", "Financial statements released"),
    ]
    
    for title, content in test_cases:
        result = analyzer.analyze(title, content)
        assert result.label == 'NEUTRAL', f"Expected NEUTRAL for: {title}"
        assert -0.05 <= result.score <= 0.05, f"Expected neutral score for: {title}"
        print(f"✓ NEUTRAL: {title[:50]} (score: {result.score:.2f})")


if __name__ == "__main__":
    print("Testing Sentiment Analyzer...\n")
    
    print("=== Positive Sentiment Tests ===")
    test_positive_sentiment()
    
    print("\n=== Negative Sentiment Tests ===")
    test_negative_sentiment()
    
    print("\n=== Neutral Sentiment Tests ===")
    test_neutral_sentiment()
    
    print("\n✅ All tests passed!")
