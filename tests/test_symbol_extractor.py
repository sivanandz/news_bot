"""
Unit tests for symbol extractor
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from symbol_extractor import SymbolExtractor


def test_company_name_extraction():
    """Test extraction of symbols from company names"""
    extractor = SymbolExtractor()
    
    test_cases = [
        ("Reliance shares surge on earnings beat", "RELIANCE"),
        ("TCS posts strong quarterly results", "TCS"),
        ("HDFC Bank announces dividend", "HDFCBANK"),
        ("Infosys wins major contract", "INFY"),
    ]
    
    for text, expected_symbol in test_cases:
        symbols = extractor.extract_symbols(text, "")
        assert expected_symbol in symbols, f"Expected {expected_symbol} in {symbols} for: {text}"
        print(f"✓ Found {expected_symbol} in: {text[:50]}")


def test_explicit_symbol_mentions():
    """Test extraction of explicitly mentioned stock symbols"""
    extractor = SymbolExtractor()
    
    test_cases = [
        ("SBIN stock price rises 5%", "company updates", "SBIN"),
        ("TATAMOTORS shares rally", "automotive sector news", "TATAMOTORS"),
    ]
    
    for title, content, expected_symbol in test_cases:
        symbols = extractor.extract_symbols(title, content)
        assert expected_symbol in symbols, f"Expected {expected_symbol} in {symbols}"
        print(f"✓ Found {expected_symbol} in: {title[:50]}")


def test_multiple_symbols():
    """Test extraction of multiple symbols from single news"""
    extractor = SymbolExtractor()
    
    title = "Reliance and TCS lead market gains"
    content = "Both companies post strong results"
    
    symbols = extractor.extract_symbols(title, content)
    
    assert "RELIANCE" in symbols, "Expected RELIANCE in symbols"
    assert "TCS" in symbols, "Expected TCS in symbols"
    print(f"✓ Found multiple symbols: {symbols}")


def test_no_false_positives():
    """Test that common words are not extracted as symbols"""
    extractor = SymbolExtractor()
    
    title = "The market sees gains for the day"
    content = "Investors are happy with market performance"
    
    symbols = extractor.extract_symbols(title, content)
    
    # Should not extract common words like THE, FOR, ARE, etc.
    excluded = ['THE', 'AND', 'FOR', 'ARE', 'DAY', 'MARKET']
    for word in excluded:
        assert word not in symbols, f"Should not extract {word} as symbol"
    
    print(f"✓ No false positives: extracted {symbols}")


if __name__ == "__main__":
    print("Testing Symbol Extractor...\n")
    
    print("=== Company Name Extraction Tests ===")
    test_company_name_extraction()
    
    print("\n=== Explicit Symbol Mention Tests ===")
    test_explicit_symbol_mentions()
    
    print("\n=== Multiple Symbols Test ===")
    test_multiple_symbols()
    
    print("\n=== False Positive Prevention Test ===")
    test_no_false_positives()
    
    print("\n✅ All tests passed!")
