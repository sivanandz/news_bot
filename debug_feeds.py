
import logging
import sys
import feedparser
from datetime import datetime
import config
from dateutil import parser as date_parser
import requests

def dump_html(url, filename):
    print(f"Fetching {url}...")
    try:
        headers = {'User-Agent': config.USER_AGENT}
        response = requests.get(url, headers=headers, timeout=10)
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(response.text)
        print(f"Saved HTML to {filename}")
    except Exception as e:
        print(f"Error fetching {url}: {e}")


# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("debug_feeds")

def test_scraper_import():
    print("\n--- Testing Scraper Import ---")
    try:
        from web_scraper import ScraperManager
        print("Successfully imported ScraperManager")
        sm = ScraperManager()
        print("Successfully initialized ScraperManager")
        # Optional: try scraping if you want, but might be slow
        print("Attempting scrape...")
        entries = sm.scrape_all() 
        print(f"Scraped {len(entries)} entries")
        if entries:
             print(f"Sample Scraped Title: {entries[0].title}")
             print(f"Sample Scraped Source: {entries[0].source}")
    except ImportError as e:
        print(f"Failed to import ScraperManager: {e}")
    except Exception as e:
        print(f"Error initializing ScraperManager: {e}")

def test_rss_feeds():
    print("\n--- Testing RSS Feeds ---")
    feedparser.USER_AGENT = config.USER_AGENT
    
    for feed_config in config.RSS_FEEDS:
        print(f"\nChecking {feed_config['name']} ({feed_config['url']})...")
        try:
            feed = feedparser.parse(feed_config['url'])
            if feed.bozo:
                print(f"  [WARNING] Bozo Error: {feed.bozo_exception}")
            
            if not feed.entries:
                print("  [ERROR] No entries found!")
                continue
                
            print(f"  Found {len(feed.entries)} entries.")
            
            # Check first entry date
            entry = feed.entries[0]
            print(f"  Sample Title: {entry.get('title', 'No Title')}")
            
            date_str = "Unknown"
            published_date = None
            
            # Date logic from feed_manager.py
            date_fields = ['published', 'updated', 'created']
            for field in date_fields:
                if hasattr(entry, field):
                    date_str = getattr(entry, field)
                    try:
                        published_date = date_parser.parse(date_str)
                        break
                    except:
                        pass
            
            if not published_date and hasattr(entry, f"{date_fields[0]}_parsed"):
                 # Simplified check
                 pass

            print(f"  Sample Date String: {date_str}")
            print(f"  Parsed Date: {published_date}")
            
            if published_date:
                # Check freshness
                now = datetime.now()
                is_today = published_date.date() == now.date()
                print(f"  Is Today ({now.date()}): {is_today}")
            else:
                print("  [WARNING] Could not parse date!")

        except Exception as e:
            print(f"  [ERROR] Exception fetching feed: {e}")

if __name__ == "__main__":
    dump_html("https://www.moneycontrol.com/news/business/markets/", "mc.html")
    dump_html("https://www.livemint.com/market", "lm.html")
    test_scraper_import()
    # test_rss_feeds()

    candidate_urls = [
        "https://nsearchives.nseindia.com/content/RSS/Corporate_Governance.xml",
        "https://nsearchives.nseindia.com/content/RSS/Corporate_Announcements.xml",
        "https://nsearchives.nseindia.com/content/RSS/Financial_Results.xml",
        "https://nsearchives.nseindia.com/content/RSS/Board_Meetings.xml",
        "https://nsearchives.nseindia.com/content/RSS/Listing.xml",
        "https://nsearchives.nseindia.com/content/RSS/SME_Announcements.xml"
    ]
    
    print("\n--- Testing Candidate RSS URLs ---")
    headers = {'User-Agent': config.USER_AGENT}
    for url in candidate_urls:
        print(f"Testing {url}...")
        try:
            resp = requests.get(url, headers=headers, timeout=10)
            print(f"  Status: {resp.status_code}")
            if resp.status_code == 200:
                content_snippet = resp.text[:100].replace('\n', ' ')
                print(f"  Content: {content_snippet}...")
                if "xml" in content_snippet.lower() or "rss" in content_snippet.lower():
                     print("  [SUCCESS] Looks like XML/RSS")
                else:
                     print("  [WARNING] Does not look like XML")
            else:
                print("  [FAILED]")
        except Exception as e:
            print(f"  [ERROR] {e}")
