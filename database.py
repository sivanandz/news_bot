"""
Database manager for storing and querying news items
"""
import sqlite3
import logging
from datetime import datetime
from typing import List, Optional
from contextlib import contextmanager

from models import NewsItem, DATABASE_SCHEMA
import config

logger = logging.getLogger(__name__)


class Database:
    """Manages SQLite database operations for news items"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.DATABASE_PATH
        self._init_database()
    
    def _init_database(self):
        """Initialize database and create tables"""
        try:
            with self.get_connection() as conn:
                conn.executescript(DATABASE_SCHEMA)
            logger.info(f"Database initialized at {self.db_path}")
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable dict-like access
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def insert_news_item(self, news_item: NewsItem) -> bool:
        """
        Insert a news item into database
        
        Args:
            news_item: NewsItem object to insert
            
        Returns:
            True if inserted, False if duplicate (already exists)
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Check if already exists (by link)
                cursor.execute(
                    "SELECT id FROM news_items WHERE link = ?",
                    (news_item.link,)
                )
                if cursor.fetchone():
                    logger.debug(f"Duplicate news item: {news_item.link}")
                    return False
                
                # Insert new item
                symbols_str = ','.join(news_item.symbols) if news_item.symbols else ''
                
                cursor.execute("""
                    INSERT INTO news_items 
                    (title, link, published_date, source, content, symbols, 
                     sentiment_score, sentiment_label, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    news_item.title,
                    news_item.link,
                    news_item.published_date,
                    news_item.source,
                    news_item.content,
                    symbols_str,
                    news_item.sentiment_score,
                    news_item.sentiment_label,
                    news_item.created_at or datetime.now()
                ))
                
                news_item.id = cursor.lastrowid
                logger.debug(f"Inserted news item: {news_item.title[:50]}")
                return True
                
        except Exception as e:
            logger.error(f"Error inserting news item: {e}")
            return False
    
    def get_recent_news(self, limit: int = 10) -> List[NewsItem]:
        """Get most recent news items"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * FROM news_items 
                    ORDER BY published_date DESC 
                    LIMIT ?
                """, (limit,))
                
                return [self._row_to_news_item(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error fetching recent news: {e}")
            return []
    
    def get_news_by_symbol(self, symbol: str, limit: int = 10) -> List[NewsItem]:
        """Get news items mentioning a specific symbol"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * FROM news_items 
                    WHERE symbols LIKE ?
                    ORDER BY published_date DESC 
                    LIMIT ?
                """, (f'%{symbol}%', limit))
                
                return [self._row_to_news_item(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error fetching news by symbol: {e}")
            return []
    
    def get_news_by_sentiment(self, sentiment_label: str, limit: int = 10) -> List[NewsItem]:
        """Get news items with specific sentiment"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT * FROM news_items 
                    WHERE sentiment_label = ?
                    ORDER BY published_date DESC 
                    LIMIT ?
                """, (sentiment_label, limit))
                
                return [self._row_to_news_item(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.error(f"Error fetching news by sentiment: {e}")
            return []
    
    def get_statistics(self) -> dict:
        """Get database statistics"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Total count
                cursor.execute("SELECT COUNT(*) FROM news_items")
                total = cursor.fetchone()[0]
                
                # Sentiment distribution
                cursor.execute("""
                    SELECT sentiment_label, COUNT(*) as count 
                    FROM news_items 
                    GROUP BY sentiment_label
                """)
                sentiment_dist = {row[0]: row[1] for row in cursor.fetchall()}
                
                # Source distribution
                cursor.execute("""
                    SELECT source, COUNT(*) as count 
                    FROM news_items 
                    GROUP BY source
                    ORDER BY count DESC
                    LIMIT 10
                """)
                source_dist = {row[0]: row[1] for row in cursor.fetchall()}
                
                return {
                    'total_news': total,
                    'sentiment_distribution': sentiment_dist,
                    'source_distribution': source_dist
                }
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
    
    def _row_to_news_item(self, row: sqlite3.Row) -> NewsItem:
        """Convert database row to NewsItem object"""
        symbols = row['symbols'].split(',') if row['symbols'] else []
        symbols = [s.strip() for s in symbols if s.strip()]
        
        return NewsItem(
            id=row['id'],
            title=row['title'],
            link=row['link'],
            published_date=datetime.fromisoformat(row['published_date']),
            source=row['source'],
            content=row['content'] or '',
            symbols=symbols,
            sentiment_score=row['sentiment_score'],
            sentiment_label=row['sentiment_label'],
            created_at=datetime.fromisoformat(row['created_at'])
        )
    
    def clear_all(self):
        """Clear all news items (useful for testing)"""
        try:
            with self.get_connection() as conn:
                conn.execute("DELETE FROM news_items")
            logger.info("Cleared all news items from database")
        except Exception as e:
            logger.error(f"Error clearing database: {e}")
