"""
RSS Feed Manager for fetching and parsing Indian stock market news
"""
import feedparser
import logging
from datetime import datetime
from typing import List, Optional
from dateutil import parser as date_parser
import time

from models import FeedEntry
import config

logger = logging.getLogger(__name__)


class FeedManager:
    """Manages fetching and parsing RSS feeds"""
    
    def __init__(self):
        self.feeds = config.RSS_FEEDS
        self.seen_links = set()  # Track seen links for deduplication
        feedparser.USER_AGENT = config.USER_AGENT
    
    def fetch_all_feeds(self) -> List[FeedEntry]:
        """Fetch and parse all configured RSS feeds"""
        all_entries = []
        
        for feed_config in self.feeds:
            try:
                entries = self.fetch_feed(feed_config)
                all_entries.extend(entries)
                logger.info(f"Fetched {len(entries)} entries from {feed_config['name']}")
            except Exception as e:
                logger.error(f"Error fetching feed {feed_config['name']}: {e}")
        
        return all_entries
    
    def fetch_feed(self, feed_config: dict) -> List[FeedEntry]:
        """Fetch and parse a single RSS feed"""
        entries = []
        
        try:
            # Parse the RSS feed
            feed = feedparser.parse(
                feed_config['url'],
                request_headers={'User-Agent': config.USER_AGENT}
            )
            
            # Check for parsing errors
            if feed.bozo and not feed.entries:
                logger.warning(f"Feed parsing error for {feed_config['name']}: {feed.bozo_exception}")
                return entries
            
            # Process each entry
            for entry in feed.entries:
                try:
                    feed_entry = self._parse_entry(entry, feed_config['name'])
                    if feed_entry and feed_entry.link not in self.seen_links:
                        entries.append(feed_entry)
                        self.seen_links.add(feed_entry.link)
                except Exception as e:
                    logger.error(f"Error parsing entry: {e}")
            
        except Exception as e:
            logger.error(f"Error fetching feed {feed_config['url']}: {e}")
        
        return entries
    
    def _parse_entry(self, entry, source_name: str) -> Optional[FeedEntry]:
        """Parse a single RSS feed entry"""
        try:
            # Extract title
            title = entry.get('title', '').strip()
            if not title:
                return None
            
            # Extract link
            link = entry.get('link', '').strip()
            if not link:
                return None
            
            # Extract published date
            published_date = self._parse_date(entry)
            
            # Extract description/content
            description = ''
            content = ''
            
            if hasattr(entry, 'summary'):
                description = entry.summary
                content = entry.summary
            
            if hasattr(entry, 'description'):
                description = entry.description
                content = entry.description
            
            # Some feeds have full content
            if hasattr(entry, 'content') and entry.content:
                content = entry.content[0].value if isinstance(entry.content, list) else entry.content
            
            # Clean up HTML tags if present
            content = self._clean_html(content)
            description = self._clean_html(description)
            
            return FeedEntry(
                title=title,
                link=link,
                published_date=published_date,
                source=source_name,
                description=description,
                content=content
            )
            
        except Exception as e:
            logger.error(f"Error parsing entry: {e}")
            return None
    
    def _parse_date(self, entry) -> datetime:
        """Parse published date from entry"""
        # Try different date fields
        date_fields = ['published', 'updated', 'created']
        
        for field in date_fields:
            if hasattr(entry, field):
                try:
                    date_str = getattr(entry, field)
                    return date_parser.parse(date_str)
                except:
                    pass
            
            # Try with _parsed suffix
            parsed_field = f"{field}_parsed"
            if hasattr(entry, parsed_field):
                try:
                    time_struct = getattr(entry, parsed_field)
                    return datetime(*time_struct[:6])
                except:
                    pass
        
        # Fallback to current time
        return datetime.now()
    
    def _clean_html(self, text: str) -> str:
        """Remove HTML tags from text"""
        if not text:
            return ""
        
        # Simple HTML tag removal (for basic cleaning)
        import re
        text = re.sub('<[^<]+?>', '', text)
        text = re.sub(r'\s+', ' ', text)  # Normalize whitespace
        return text.strip()
    
    def reset_seen_links(self):
        """Reset the seen links cache (useful for testing)"""
        self.seen_links.clear()
