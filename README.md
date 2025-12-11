# Indian Stock News Scanner Bot

A real-time news scanner for Indian stock market with sentiment analysis, similar to Zerodha Pulse.

## Features

- 📰 **Live RSS Feed Monitoring** from 10+ free Indian financial news sources
- 🕷️ **Web Scraping** of major news sites (MoneyControl, Economic Times, LiveMint)
- 🎯 **Sentiment Analysis** using VADER (free, no API keys required)
- 📊 **Stock Symbol Extraction** automatically identifies NSE/BSE stocks mentioned in news
- 💾 **SQLite Database** stores news with sentiment scores for historical analysis
- 🎨 **Color-coded Console Output** (Green=Positive, Red=Negative, Yellow=Neutral)
- ⚡ **Real-time Updates** with 30-second polling interval (configurable)
- 🤖 **Ethical Scraping** with rate limiting and respect for robots.txt

## RSS Feed Sources

- Economic Times - Markets
- Livemint - Markets
- MoneyControl - Market Reports
- Investing.com India
- Business Standard - Market News
- Business Standard - Stock Market Today
- Hindu BusinessLine - Markets
- Financial Express - Markets

## Web Scraping Sources

- MoneyControl - Market News
- Economic Times - Stock News
- LiveMint - Markets

> **Note**: Web scraping includes a 2-second delay between requests for ethical scraping practices.

- Financial Express - Indian Markets

## Installation

1. Clone the repository:

```bash
git clone <repository-url>
cd news_bot
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Start Live Scanner

```bash
python main.py
```

The scanner will continuously monitor RSS feeds and display news with sentiment analysis in real-time.

### Configuration

Edit `config.py` to customize:

- Polling interval (default: 30 seconds)
- RSS feed sources
- Sentiment thresholds
- Database path

### Query Stored News

Using SQLite:

```bash
# View recent news
sqlite3 news_bot.db "SELECT title, symbols, sentiment_label, published_date FROM news_items ORDER BY published_date DESC LIMIT 10;"

# Query news for specific stock
sqlite3 news_bot.db "SELECT title, sentiment_label FROM news_items WHERE symbols LIKE '%RELIANCE%';"

# Get sentiment distribution
sqlite3 news_bot.db "SELECT sentiment_label, COUNT(*) FROM news_items GROUP BY sentiment_label;"
```

## Architecture

```
news_bot/
├── main.py                 # Entry point
├── config.py              # Configuration
├── models.py              # Data models
├── feed_manager.py        # RSS feed fetching
├── symbol_extractor.py    # Stock symbol extraction
├── sentiment_analyzer.py  # Sentiment analysis
├── database.py            # Database operations
├── scanner.py             # Main scanner service
└── requirements.txt       # Dependencies
```

## How It Works

1. **Fetch**: Polls RSS feeds every 30 seconds
2. **Extract**: Identifies stock symbols from news content
3. **Analyze**: Performs sentiment analysis using VADER
4. **Store**: Saves to SQLite database with deduplication
5. **Display**: Shows real-time updates in console with color coding

## Sentiment Analysis

Uses VADER (Valence Aware Dictionary and sEntiment Reasoner):

- Score range: -1 (very negative) to +1 (very positive)
- Thresholds:
  - POSITIVE: score > 0.05
  - NEGATIVE: score < -0.05
  - NEUTRAL: -0.05 ≤ score ≤ 0.05

## License

MIT License
