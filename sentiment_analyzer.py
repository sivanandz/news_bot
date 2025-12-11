"""
Sentiment Analyzer using VADER for Indian stock market news
"""
import logging
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from models import SentimentResult
import config

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Analyzes sentiment of news using VADER with Indian market customization"""
    
    def __init__(self):
        self.analyzer = SentimentIntensityAnalyzer()
        self._customize_lexicon()
        self.thresholds = config.SENTIMENT_THRESHOLDS
    
    def _customize_lexicon(self):
        """Add Indian market-specific keywords to VADER lexicon"""
        # Positive keywords with intensity scores
        for word in config.MARKET_KEYWORDS['positive']:
            # Add with positive intensity (2.0 is moderately positive)
            self.analyzer.lexicon[word] = 2.5
            self.analyzer.lexicon[word.lower()] = 2.5
        
        # Negative keywords with intensity scores
        for word in config.MARKET_KEYWORDS['negative']:
            # Add with negative intensity (-2.0 is moderately negative)
            self.analyzer.lexicon[word] = -2.5
            self.analyzer.lexicon[word.lower()] = -2.5
        
        logger.info("Customized VADER lexicon with Indian market keywords")
    
    def analyze(self, title: str, content: str) -> SentimentResult:
        """
        Analyze sentiment of news item
        
        Args:
            title: News title (weighted more heavily)
            content: News content/description
            
        Returns:
            SentimentResult with score and label
        """
        # Combine title and content, with title weighted more heavily
        # Title appears 3 times to give it 3x weight
        combined_text = f"{title} {title} {title} {content}"
        
        # Get VADER sentiment scores
        scores = self.analyzer.polarity_scores(combined_text)
        
        # Extract scores
        compound_score = scores['compound']
        positive = scores['pos']
        negative = scores['neg']
        neutral = scores['neu']
        
        # Determine label based on compound score and thresholds
        label = self._get_sentiment_label(compound_score)
        
        logger.debug(f"Sentiment analysis - Score: {compound_score:.3f}, Label: {label}, Title: {title[:50]}")
        
        return SentimentResult(
            score=compound_score,
            label=label,
            positive=positive,
            negative=negative,
            neutral=neutral
        )
    
    def _get_sentiment_label(self, compound_score: float) -> str:
        """Convert compound score to sentiment label"""
        if compound_score > self.thresholds['positive']:
            return 'POSITIVE'
        elif compound_score < self.thresholds['negative']:
            return 'NEGATIVE'
        else:
            return 'NEUTRAL'
    
    def analyze_batch(self, news_items: list) -> list:
        """
        Analyze sentiment for multiple news items
        
        Args:
            news_items: List of (title, content) tuples
            
        Returns:
            List of SentimentResult objects
        """
        results = []
        for title, content in news_items:
            result = self.analyze(title, content)
            results.append(result)
        return results
