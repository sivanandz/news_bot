"""
Data models for Indian Stock News Scanner Bot
"""
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


@dataclass
class NewsItem:
    """Represents a single news item from RSS feed"""
    title: str
    link: str
    published_date: datetime
    source: str
    content: str
    symbols: List[str]  # Stock symbols mentioned in the news
    sentiment_score: float  # -1 to +1
    sentiment_label: str  # POSITIVE, NEGATIVE, NEUTRAL
    id: Optional[int] = None
    created_at: Optional[datetime] = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()


@dataclass
class SentimentResult:
    """Result of sentiment analysis"""
    score: float  # Compound score from -1 to +1
    label: str  # POSITIVE, NEGATIVE, or NEUTRAL
    positive: float  # Positive intensity (0 to 1)
    negative: float  # Negative intensity (0 to 1)
    neutral: float  # Neutral intensity (0 to 1)


@dataclass
class FeedEntry:
    """Parsed RSS feed entry"""
    title: str
    link: str
    published_date: datetime
    source: str
    description: str
    content: str


# Database schema
DATABASE_SCHEMA = """
CREATE TABLE IF NOT EXISTS news_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    link TEXT UNIQUE NOT NULL,
    published_date TIMESTAMP NOT NULL,
    source TEXT NOT NULL,
    content TEXT,
    symbols TEXT,  -- Comma-separated list of symbols
    sentiment_score REAL NOT NULL,
    sentiment_label TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_published_date ON news_items(published_date DESC);
CREATE INDEX IF NOT EXISTS idx_symbols ON news_items(symbols);
CREATE INDEX IF NOT EXISTS idx_sentiment_label ON news_items(sentiment_label);
CREATE INDEX IF NOT EXISTS idx_source ON news_items(source);
"""
