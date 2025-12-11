"""
News Scanner - Main service orchestrating the live scanning
"""
import logging
import time
import threading
from datetime import datetime
from typing import Callable, Optional

from feed_manager import FeedManager
from symbol_extractor import SymbolExtractor
from sentiment_analyzer import SentimentAnalyzer
from database import Database
from models import NewsItem, FeedEntry
import config

# Import web scraper if available
try:
    from web_scraper import ScraperManager
    WEB_SCRAPING_ENABLED = True
except ImportError:
    WEB_SCRAPING_ENABLED = False
    logger.warning("Web scraping not available (missing dependencies)")

logger = logging.getLogger(__name__)


class NewsScanner:
    """
    Main news scanner service that orchestrates:
    1. Fetching RSS feeds
    2. Scraping news websites (optional)
    3. Extracting stock symbols
    4. Analyzing sentiment
    5. Storing in database
    6. Notifying listeners of new news
    """
    
    def __init__(self, on_news_callback: Optional[Callable[[NewsItem], None]] = None, enable_scraping: bool = True):
        """
        Initialize news scanner
        
        Args:
            on_news_callback: Optional callback function called when new news is found
            enable_scraping: Whether to enable web scraping in addition to RSS feeds
        """
        self.feed_manager = FeedManager()
        self.symbol_extractor = SymbolExtractor()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.database = Database()
        
        # Initialize web scraper if enabled
        self.scraper_manager = None
        if enable_scraping and WEB_SCRAPING_ENABLED:
            self.scraper_manager = ScraperManager()
            logger.info("Web scraping enabled")
        
        self.on_news_callback = on_news_callback
        
        self.is_running = False
        self.scan_thread: Optional[threading.Thread] = None
        self.polling_interval = config.POLLING_INTERVAL
        
        logger.info("NewsScanner initialized")
    
    def start(self):
        """Start the continuous scanning service"""
        if self.is_running:
            logger.warning("Scanner is already running")
            return
        
        self.is_running = True
        self.scan_thread = threading.Thread(target=self._scan_loop, daemon=True)
        self.scan_thread.start()
        logger.info(f"Scanner started with {self.polling_interval}s polling interval")
    
    def stop(self):
        """Stop the scanning service"""
        if not self.is_running:
            return
        
        logger.info("Stopping scanner...")
        self.is_running = False
        
        if self.scan_thread:
            self.scan_thread.join(timeout=5)
        
        logger.info("Scanner stopped")
    
    def _scan_loop(self):
        """Main scanning loop"""
        while self.is_running:
            try:
                self.scan_once()
            except Exception as e:
                logger.error(f"Error in scan loop: {e}", exc_info=True)
            
            # Sleep for polling interval
            time.sleep(self.polling_interval)
    
    def scan_once(self):
        """Perform a single scan of all feeds and scrapers"""
        logger.info("Starting scan (RSS + Web Scraping)...")
        start_time = time.time()
        
        # Fetch from RSS feeds
        feed_entries = self.feed_manager.fetch_all_feeds()
        logger.info(f"Fetched {len(feed_entries)} RSS feed entries")
        
        # Fetch from web scrapers (if enabled)
        if self.scraper_manager:
            try:
                scraped_entries = self.scraper_manager.scrape_all()
                feed_entries.extend(scraped_entries)
                logger.info(f"Added {len(scraped_entries)} scraped entries")
            except Exception as e:
                logger.error(f"Error in web scraping: {e}")
        
        if not feed_entries:
            logger.warning("No entries fetched from any source")
            return
        
        logger.info(f"Total entries to process: {len(feed_entries)}")
        
        # Process each entry
        new_count = 0
        skipped_old = 0
        for entry in feed_entries:
            try:
                # Filter by date - only accept fresh news from today
                if not self._is_news_fresh(entry.published_date):
                    skipped_old += 1
                    continue
                
                news_item = self._process_entry(entry)
                if news_item:
                    # Try to insert into database
                    if self.database.insert_news_item(news_item):
                        new_count += 1
                        
                        # Call callback for new news
                        if self.on_news_callback:
                            try:
                                self.on_news_callback(news_item)
                            except Exception as e:
                                logger.error(f"Error in news callback: {e}")
            except Exception as e:
                logger.error(f"Error processing entry: {e}")
        
        elapsed = time.time() - start_time
        if skipped_old > 0:
            logger.info(f"Skipped {skipped_old} old news items (not from today)")
        logger.info(f"Scan complete: {new_count} new items in {elapsed:.2f}s")
    
    def _is_news_fresh(self, published_date: datetime) -> bool:
        """Check if news is fresh enough based on configuration"""
        from datetime import timedelta
        
        now = datetime.now()
        
        # If ONLY_TODAY_NEWS is enabled, check if news is from today
        if config.ONLY_TODAY_NEWS:
            return published_date.date() == now.date()
        
        # Otherwise check if within MAX_NEWS_AGE_HOURS
        max_age = timedelta(hours=config.MAX_NEWS_AGE_HOURS)
        age = now - published_date
        return age <= max_age
    
    def _process_entry(self, entry: FeedEntry) -> Optional[NewsItem]:
        """
        Process a single feed entry through the pipeline:
        Extract symbols -> Analyze sentiment -> Create NewsItem
        """
        try:
            # Extract stock symbols
            symbols = self.symbol_extractor.extract_symbols(
                entry.title,
                entry.content
            )
            
            # Analyze sentiment
            sentiment = self.sentiment_analyzer.analyze(
                entry.title,
                entry.content
            )
            
            # Create NewsItem
            news_item = NewsItem(
                title=entry.title,
                link=entry.link,
                published_date=entry.published_date,
                source=entry.source,
                content=entry.content,
                symbols=symbols,
                sentiment_score=sentiment.score,
                sentiment_label=sentiment.label
            )
            
            return news_item
            
        except Exception as e:
            logger.error(f"Error processing entry: {e}")
            return None
    
    def get_statistics(self) -> dict:
        """Get scanner statistics"""
        db_stats = self.database.get_statistics()
        
        stats = {
            'is_running': self.is_running,
            'polling_interval': self.polling_interval,
            'feed_count': len(config.RSS_FEEDS),
            **db_stats
        }
        
        return stats
