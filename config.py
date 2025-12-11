"""
Configuration settings for Indian Stock News Scanner Bot
"""
import os

# Database configuration
DATABASE_PATH = "news_bot.db"

# Polling interval in seconds (how often to check RSS feeds)
POLLING_INTERVAL = 30  # 30 seconds for live updates

# RSS Feed Sources for Indian Stock Market News
RSS_FEEDS = [
    # --- NSE (Priority) ---
    {
        "name": "NSE - Corporate Announcements",
        "url": "https://nsearchives.nseindia.com/content/RSS/Online_announcements.xml"
    },
    {
        "name": "NSE - Board Meetings",
        "url": "https://nsearchives.nseindia.com/content/RSS/Board_Meetings.xml"
    },
    {
        "name": "NSE - Financial Results",
        "url": "https://nsearchives.nseindia.com/content/RSS/Financial_Results.xml"
    },
    {
        "name": "NSE - Corporate Actions",
        "url": "https://nsearchives.nseindia.com/content/RSS/Corporate_action.xml"
    },
    {
        "name": "NSE - Corporate Governance",
        "url": "https://nsearchives.nseindia.com/content/RSS/Corporate_Governance.xml"
    },
    {
        "name": "NSE - Circulars",
        "url": "https://nsearchives.nseindia.com/content/RSS/Circulars.xml"
    },
    
    # --- Other Market News ---
    {
        "name": "Livemint - Markets",
        "url": "https://www.livemint.com/rss/markets"
    },
    {
        "name": "Business Standard - Markets",
        "url": "https://www.business-standard.com/rss/markets-106.rss"
    },
    {
        "name": "MarketWatch - Real-time Headlines",
        "url": "https://feeds.content.dowjones.io/public/rss/mw_realtimeheadlines"
    },
    {
        "name": "Seeking Alpha - Market Currents",
        "url": "https://seekingalpha.com/market_currents.xml"
    },
    {
        "name": "Finshots",
        "url": "https://finshots.in/archive/rss/"
    },
    {
        "name": "Zerodha Pulse",
        "url": "https://pulse.zerodha.com/feed.xml"
    },
    {
        "name": "Investing.com India",
        "url": "https://in.investing.com/rss/news.rss"
    },
]

# Sentiment analysis thresholds
SENTIMENT_THRESHOLDS = {
    "positive": 0.05,   # Score > 0.05 is positive
    "negative": -0.05,  # Score < -0.05 is negative
    # Between -0.05 and 0.05 is neutral
}

# Indian market-specific keywords for sentiment weighting
# These words will have enhanced impact on sentiment scores
MARKET_KEYWORDS = {
    "positive": [
        "rally", "rallies", "surge", "surges", "gains", "profit", "profits",
        "growth", "record", "high", "bullish", "buy", "upgrade", "upside",
        "breakthrough", "strong", "robust", "beat", "beats", "outperform"
    ],
    "negative": [
        "crash", "crashes", "plunge", "plunges", "falls", "loss", "losses",
        "scam", "fraud", "investigation", "bearish", "sell", "downgrade",
        "downside", "weak", "miss", "misses", "underperform", "concern", "worries"
    ]
}

# Common Indian company names to stock symbol mapping
# This helps extract symbols even when only company name is mentioned
COMPANY_TO_SYMBOL = {
    "reliance": "RELIANCE",
    "tcs": "TCS",
    "infosys": "INFY",
    "wipro": "WIPRO",
    "hdfc": "HDFCBANK",
    "icici": "ICICIBANK",
    "sbi": "SBIN",
    "bharti airtel": "BHARTIARTL",
    "airtel": "BHARTIARTL",
    "itc": "ITC",
    "hindustan unilever": "HINDUNILVR",
    "hul": "HINDUNILVR",
    "bajaj": "BAJFINANCE",
    "maruti": "MARUTI",
    "mahindra": "M&M",
    "tata motors": "TATAMOTORS",
    "adani": "ADANIENT",
    "larsen": "LT",
    "l&t": "LT",
    "axis": "AXISBANK",
    "kotak": "KOTAKBANK",
    "sun pharma": "SUNPHARMA",
    "dr reddy": "DRREDDY",
    "asian paints": "ASIANPAINT",
    "nestle": "NESTLEIND",
    "titan": "TITAN",
    "ultratech": "ULTRACEMCO",
    "power grid": "POWERGRID",
    "ntpc": "NTPC",
    "ongc": "ONGC",
    "coal india": "COALINDIA",
    "grasim": "GRASIM",
}

# Logging configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "datefmt": "%Y-%m-%d %H:%M:%S"
}

# HTTP request configuration
REQUEST_TIMEOUT = 10  # seconds
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# News freshness filter
# Only accept news from today (0 days old) or within last N hours
MAX_NEWS_AGE_HOURS = 24  # Only accept news from last 24 hours (today)
ONLY_TODAY_NEWS = True  # If True, only accept news from current day
