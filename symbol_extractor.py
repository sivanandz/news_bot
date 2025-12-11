"""
Stock Symbol Extractor for identifying Indian stocks mentioned in news
"""
import re
import logging
from typing import List, Set

import config

logger = logging.getLogger(__name__)


class SymbolExtractor:
    """Extracts stock symbols from news content"""
    
    def __init__(self):
        self.company_to_symbol = config.COMPANY_TO_SYMBOL
        
        # Regex patterns for NSE/BSE stock symbols
        # NSE symbols are typically uppercase letters, sometimes with '&' or '-'
        self.symbol_pattern = re.compile(r'\b([A-Z&]{2,20})\b')
        
        # Pattern for common mentions like "RELIANCE shares" or "TCS stock"
        self.stock_mention_pattern = re.compile(
            r'\b([A-Z][A-Z&]{1,19})\s*(?:shares|stock|equity|scrip)\b',
            re.IGNORECASE
        )
    
    def extract_symbols(self, title: str, content: str) -> List[str]:
        """
        Extract stock symbols from news title and content using context-aware filtering
        Only processes India-related market news.
        
        Args:
            title: News title
            content: News content/description
            
        Returns:
            List of unique stock symbols found, filtered by relevance
        """
        # Combine title and content for analysis
        text = f"{title} {content}"
        text_lower = text.lower()
        
        # FIRST: Check if this is India-related market news
        # Skip if it's about foreign markets
        if not self._is_indian_market_news(text_lower):
            logger.debug(f"Skipping non-Indian market news: {title[:50]}...")
            return []
        
        # Check if this is likely a crypto/non-stock article
        crypto_keywords = ['bitcoin', 'cryptocurrency', 'crypto', 'blockchain', 'btc', 'ethereum', 'eth']
        is_crypto_article = any(keyword in text_lower for keyword in crypto_keywords)
        
        # Check if this is an IPO/GMP article
        ipo_keywords = ['grey market premium', 'gmp', 'ipo listing', 'ipo allotment', 'ipo subscription']
        is_ipo_article = any(keyword in text_lower for keyword in ipo_keywords)
        
        symbol_scores = {}  # symbol -> relevance score
        
        # 1. Check for company names in our mapping (high confidence)
        for company_name, symbol in self.company_to_symbol.items():
            if company_name in text_lower:
                # Score based on frequency and position
                title_mentions = title.lower().count(company_name)
                content_mentions = text_lower.count(company_name)
                
                # Title mentions are worth more
                score = (title_mentions * 3) + content_mentions
                
                if score > 0:
                    symbol_scores[symbol] = symbol_scores.get(symbol, 0) + score
                    logger.debug(f"Found company name '{company_name}' -> {symbol} (score: {score})")
        
        # 2. Extract explicit stock mentions (e.g., "TCS stock", "RELIANCE shares")
        stock_mentions = self.stock_mention_pattern.findall(title + " " + content)
        for mention in stock_mentions:
            if self._is_valid_symbol(mention):
                mention_upper = mention.upper()
                symbol_scores[mention_upper] = symbol_scores.get(mention_upper, 0) + 2
                logger.debug(f"Found stock mention: {mention}")
        
        # 3. Extract potential symbols from uppercase words in title
        title_words = self.symbol_pattern.findall(title)
        for word in title_words:
            if self._is_valid_symbol(word) and len(word) >= 3:
                word_upper = word.upper()
                
                # Skip if this is a crypto article and word looks crypto-related
                if is_crypto_article and word_upper in ['BTC', 'ETH', 'USDT', 'USDC']:
                    continue
                    
                # Skip GMP if this is an IPO article
                if is_ipo_article and word_upper == 'GMP':
                    continue
                
                # Additional validation: check if it's likely a stock symbol
                if self._looks_like_symbol(word, text_lower):
                    symbol_scores[word_upper] = symbol_scores.get(word_upper, 0) + 1
                    logger.debug(f"Found potential symbol in title: {word}")
        
        # Filter out low-relevance symbols (score < 1 means very weak match)
        # Also limit to top 5 most relevant symbols per article
        relevant_symbols = [
            symbol for symbol, score in sorted(
                symbol_scores.items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:5]
            if score >= 1
        ]
        
        return sorted(relevant_symbols)
    
    def _is_indian_market_news(self, text_lower: str) -> bool:
        """
        Check if the article is about Indian stock markets
        Returns False for foreign stock news (US, China, etc.)
        """
        # Keywords that indicate foreign markets (immediate reject)
        foreign_indicators = [
            'wall street', 'nasdaq', 'dow jones', 's&p 500', 'nyse', 'tsx',
            'shanghai stock', 'hang seng', 'nikkei', 'ftse', 'dax',
            'us stock', 'american stock', 'chinese stock', 'japanese stock',
            'federal reserve', 'fed rate', 'us treasury', 'wall st',
            'silicon valley', 'fortune 500', 'us market', 'china market'
        ]
        
        for indicator in foreign_indicators:
            if indicator in text_lower:
                return False
        
        # Keywords that strongly indicate Indian markets (immediate accept)
        indian_indicators = [
            'nse', 'bse', 'bombay stock exchange', 'national stock exchange',
            'sensex', 'nifty', 'sebi', 'indian stock', 'india stock',
            'mumbai stock', 'dalal street', 'nifty 50', 'bank nifty',
            'reserve bank of india', 'rbi', 'indian market', 'india market'
        ]
        
        for indicator in indian_indicators:
            if indicator in text_lower:
                return True
        
        # If we have any Indian company names from our mapping, it's likely Indian news
        for company_name in self.company_to_symbol.keys():
            if company_name in text_lower:
                return True
        
        # Default: assume it's Indian if it mentions general stock terms
        # (since our feeds are primarily Indian sources)
        general_stock_terms = ['stock', 'share', 'market', 'equity', 'trading']
        return any(term in text_lower for term in general_stock_terms)
    
    def _is_valid_symbol(self, symbol: str) -> bool:
        """Check if a string could be a valid stock symbol"""
        if not symbol:
            return False
        
        # Length check (most Indian stocks are 2-12 characters)
        if len(symbol) < 2 or len(symbol) > 20:
            return False
        
        # Should be mostly uppercase letters
        if not symbol.isupper():
            return False
        
        # Filter out common words that aren't stock symbols
        excluded_words = {
            'THE', 'AND', 'FOR', 'ARE', 'BUT', 'NOT', 'YOU', 'ALL',
            'CAN', 'HER', 'WAS', 'ONE', 'OUR', 'OUT', 'DAY', 'GET',
            'HAS', 'HIM', 'HIS', 'HOW', 'ITS', 'MAY', 'NEW', 'NOW',
            'OLD', 'SEE', 'TWO', 'WAY', 'WHO', 'BOY', 'DID', 'CAR',
            'LET', 'PUT', 'SAY', 'SHE', 'TOO', 'USE', 'NSE', 'BSE',
            'IPO', 'AGM', 'CEO', 'CFO', 'RBI', 'SEBI', 'GST', 'GDP',
            'FII', 'DII', 'ETF', 'NAV', 'PAN', 'KYC', 'SMS', 'OTP',
            'API', 'APP', 'USA', 'UAE', 'COVID', 'INDIA', 'INDIAN',
            'MARKET', 'MARKETS', 'STOCK', 'STOCKS', 'SHARE', 'SHARES',
            'MCAP', 'NIFTY', 'SENSEX', 'SMALLCAP', 'MIDCAP', 'LARGECAP',
            # Crypto and non-stock terms
            'BTC', 'BITCOIN', 'ETH', 'ETHEREUM', 'CRYPTO', 'CRYPTOCURRENCY',
            'GMP',  # Grey Market Premium (IPO term, not a stock)
            'UDHYAM', 'UDHYOG', 'UDHRP',  # Government scheme acronyms
        }
        
        if symbol in excluded_words:
            return False
        
        return True
    
    def _looks_like_symbol(self, word: str, context: str) -> bool:
        """
        Additional checks to see if a word is likely a stock symbol
        based on context
        """
        # If it's in our known symbols list, definitely include it
        if word.upper() in self.company_to_symbol.values():
            return True
        
        # Check if word appears near stock-related keywords
        word_lower = word.lower()
        stock_keywords = [
            'stock', 'share', 'equity', 'scrip', 'company', 'firm',
            'rises', 'falls', 'gains', 'loses', 'profit', 'loss',
            'quarter', 'q1', 'q2', 'q3', 'q4', 'fy', 'revenue'
        ]
        
        # Simple proximity check
        for keyword in stock_keywords:
            if keyword in context and word_lower in context:
                # Check if they're within ~50 characters of each other
                word_pos = context.find(word_lower)
                keyword_pos = context.find(keyword)
                if word_pos >= 0 and keyword_pos >= 0:
                    if abs(word_pos - keyword_pos) < 50:
                        return True
        
        # If word appears multiple times, more likely to be important
        if context.count(word_lower) >= 2:
            return True
        
        return False
