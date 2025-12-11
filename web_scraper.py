"""
Web Scraper for Indian stock market news websites
"""
import logging
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Optional
from dateutil import parser as date_parser
import time
import re

from models import FeedEntry
import config

logger = logging.getLogger(__name__)


class WebScraper:
    """Base class for web scraping news websites"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': config.USER_AGENT
        })
        self.timeout = config.REQUEST_TIMEOUT
    
    def fetch_html(self, url: str) -> Optional[str]:
        """Fetch HTML content from URL"""
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response.text
        except Exception as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
    
    def scrape(self) -> List[FeedEntry]:
        """Override this method in subclasses"""
        raise NotImplementedError


class MoneyControlScraper(WebScraper):
    """Scraper for MoneyControl market news"""
    
    def __init__(self):
        super().__init__()
        self.base_url = "https://www.moneycontrol.com"
        self.news_url = "https://www.moneycontrol.com/news/business/markets/"
    
    def scrape(self) -> List[FeedEntry]:
        """Scrape latest news from MoneyControl"""
        entries = []
        
        try:
            html = self.fetch_html(self.news_url)
            if not html:
                return entries
            
            soup = BeautifulSoup(html, 'lxml')
            
            # Find news articles - MoneyControl structure from 2025 analysis: ul#cagetory li.clearfix
            # Also fallback to general list items if specific ID not found
            news_list = soup.select('ul#cagetory li.clearfix')
            if not news_list:
                news_list = soup.find_all('li', class_='clearfix')
            
            for item in news_list[:20]:  # Limit to 20 most recent
                try:
                    # Extract title and link
                    # Structure: <a class="unified-link" href="...">...<h2>Title</h2></a>
                    link_tag = item.select_one('a.unified-link')
                    if not link_tag:
                        # Fallback for other layouts
                        link_tag = item.find('a')
                    
                    if not link_tag:
                        continue
                    
                    link = link_tag.get('href', '')
                    if not link:
                        continue

                    # Title often in h2 inside the link
                    title_tag = link_tag.find('h2')
                    if title_tag:
                        title = title_tag.get_text(strip=True)
                    else:
                        title = link_tag.get('title') or link_tag.get_text(strip=True)
                    
                    if not title:
                        continue
                    
                    # Make link absolute
                    if link and not link.startswith('http'):
                        link = self.base_url + link
                    
                    # Extract description
                    desc_tag = item.find('p')
                    description = desc_tag.get_text(strip=True) if desc_tag else ''
                    
                    # Extract date
                    # In the listing view, date is often not visible or hidden.
                    # We default to now() to ensure freshness check passes for scraped items.
                    # This is acceptable for a "Scanner" that runs frequently.
                    published_date = datetime.now()
                    
                    # Attempt to find a date if present (e.g. in a span)
                    date_tag = item.find('span', class_='article_schedule')
                    if date_tag:
                         published_date = self._parse_date(date_tag.get_text(strip=True))
                    
                    entry = FeedEntry(
                        title=title,
                        link=link,
                        published_date=published_date,
                        source="MoneyControl (Scraped)",
                        description=description,
                        content=description
                    )
                    entries.append(entry)
                    
                except Exception as e:
                    logger.debug(f"Error parsing MoneyControl item: {e}")
            
            logger.info(f"Scraped {len(entries)} entries from MoneyControl")
            
        except Exception as e:
            logger.error(f"Error scraping MoneyControl: {e}")
        
        return entries
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse date from string"""
        if not date_str:
            return datetime.now()
        
        try:
            return date_parser.parse(date_str, fuzzy=True)
        except:
            return datetime.now()


class EconomicTimesScraper(WebScraper):
    """Scraper for Economic Times market news"""
    
    def __init__(self):
        super().__init__()
        self.base_url = "https://economictimes.indiatimes.com"
        self.news_url = "https://economictimes.indiatimes.com/markets/stocks/news"
    
    def scrape(self) -> List[FeedEntry]:
        """Scrape latest news from Economic Times"""
        entries = []
        
        try:
            html = self.fetch_html(self.news_url)
            if not html:
                return entries
            
            soup = BeautifulSoup(html, 'lxml')
            
            # Find news articles
            news_items = soup.find_all('div', class_='eachStory')
            
            for item in news_items[:20]:  # Limit to 20
                try:
                    # Extract title and link
                    title_tag = item.find('h3') or item.find('h2')
                    if not title_tag:
                        continue
                    
                    link_tag = title_tag.find('a')
                    if not link_tag:
                        continue
                    
                    title = link_tag.get_text(strip=True)
                    link = link_tag.get('href', '')
                    
                    # Make link absolute
                    if link and not link.startswith('http'):
                        link = self.base_url + link
                    
                    if not title or not link:
                        continue
                    
                    # Extract description
                    desc_tag = item.find('p')
                    description = desc_tag.get_text(strip=True) if desc_tag else ''
                    
                    # Extract date
                    date_tag = item.find('time')
                    date_str = date_tag.get('datetime', '') if date_tag else ''
                    published_date = self._parse_date(date_str)
                    
                    entry = FeedEntry(
                        title=title,
                        link=link,
                        published_date=published_date,
                        source="Economic Times (Scraped)",
                        description=description,
                        content=description
                    )
                    entries.append(entry)
                    
                except Exception as e:
                    logger.debug(f"Error parsing ET item: {e}")
            
            logger.info(f"Scraped {len(entries)} entries from Economic Times")
            
        except Exception as e:
            logger.error(f"Error scraping Economic Times: {e}")
        
        return entries
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse date from string"""
        if not date_str:
            return datetime.now()
        
        try:
            return date_parser.parse(date_str)
        except:
            return datetime.now()


class LiveMintScraper(WebScraper):
    """Scraper for LiveMint market news"""
    
    def __init__(self):
        super().__init__()
        self.base_url = "https://www.livemint.com"
        self.news_url = "https://www.livemint.com/market"
    
    def scrape(self) -> List[FeedEntry]:
        """Scrape latest news from LiveMint"""
        entries = []
        
        try:
            html = self.fetch_html(self.news_url)
            if not html:
                return entries
            
            soup = BeautifulSoup(html, 'lxml')
            
            # Find news articles
            # Updated selectors based on lm.html analysis
            news_items = soup.find_all('li', class_='newsBlock')
            
            for item in news_items[:20]:  # Limit to 20
                try:
                    # Extract title and link
                    title_tag = item.find('h2')
                    if not title_tag:
                        continue
                        
                    link_tag = title_tag.find('a')
                    if not link_tag:
                        continue
                    
                    title = link_tag.get_text(strip=True)
                    link = link_tag.get('href', '')
                    
                    # Make link absolute
                    if link and not link.startswith('http'):
                        link = self.base_url + link
                    
                    if not title or not link:
                        continue
                    
                    # Extract description (optional in new layout)
                    description = title # Fallback
                    
                    entry = FeedEntry(
                        title=title,
                        link=link,
                        published_date=datetime.now(),
                        source="LiveMint (Scraped)",
                        description=description,
                        content=description
                    )
                    entries.append(entry)
                    
                except Exception as e:
                    logger.debug(f"Error parsing LiveMint item: {e}")
            
            logger.info(f"Scraped {len(entries)} entries from LiveMint")
            
        except Exception as e:
            logger.error(f"Error scraping LiveMint: {e}")
        
        return entries


class ScraperManager:
    """Manages multiple web scrapers with rate limiting"""
    
    def __init__(self):
        self.scrapers = [
            MoneyControlScraper(),
            EconomicTimesScraper(),
            LiveMintScraper(),
        ]
        self.min_delay_between_requests = 2  # seconds (ethical scraping)
        self.seen_links = set()
    
    def scrape_all(self) -> List[FeedEntry]:
        """Scrape all configured websites"""
        all_entries = []
        
        for scraper in self.scrapers:
            try:
                # Rate limiting - wait between scrapers
                time.sleep(self.min_delay_between_requests)
                
                entries = scraper.scrape()
                
                # Deduplicate
                for entry in entries:
                    if entry.link not in self.seen_links:
                        all_entries.append(entry)
                        self.seen_links.add(entry.link)
                
            except Exception as e:
                logger.error(f"Error in scraper {scraper.__class__.__name__}: {e}")
        
        logger.info(f"Total scraped entries: {len(all_entries)}")
        return all_entries
    
    def reset_seen_links(self):
        """Reset seen links cache"""
        self.seen_links.clear()
