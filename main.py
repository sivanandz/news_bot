"""
Indian Stock News Scanner Bot - Main Entry Point
"""
import logging
import signal
import sys
import time
from datetime import datetime
from colorama import init, Fore, Style

from scanner import NewsScanner
from models import NewsItem
import config

# Initialize colorama for colored console output
init(autoreset=True)

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOGGING_CONFIG['level']),
    format=config.LOGGING_CONFIG['format'],
    datefmt=config.LOGGING_CONFIG['datefmt']
)

logger = logging.getLogger(__name__)


class NewsDisplay:
    """Handles display of news items to console"""
    
    def __init__(self):
        self.news_count = 0
    
    def display_news(self, news_item: NewsItem):
        """Display a single news item with color coding"""
        self.news_count += 1
        
        # Choose color based on sentiment
        if news_item.sentiment_label == 'POSITIVE':
            color = Fore.GREEN
            emoji = "📈"
        elif news_item.sentiment_label == 'NEGATIVE':
            color = Fore.RED
            emoji = "📉"
        else:
            color = Fore.YELLOW
            emoji = "📊"
        
        # Format timestamp
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Format symbols
        symbols_str = ""
        if news_item.symbols:
            symbols_str = f" [{', '.join(news_item.symbols[:3])}]"  # Show max 3 symbols
            if len(news_item.symbols) > 3:
                symbols_str += f" +{len(news_item.symbols) - 3} more"
        
        # Format sentiment score
        score_str = f"{news_item.sentiment_score:+.2f}"
        
        # Display formatted news
        print(f"\n{color}{'─' * 80}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[{timestamp}]{Style.RESET_ALL} "
              f"{emoji} {color}{news_item.sentiment_label}{Style.RESET_ALL} "
              f"({score_str}){symbols_str}")
        print(f"{Style.BRIGHT}{news_item.title}{Style.RESET_ALL}")
        print(f"{Fore.BLUE}{news_item.source}{Style.RESET_ALL}")
        print(f"{Fore.WHITE}{Style.DIM}{news_item.link}{Style.RESET_ALL}")
    
    def display_header(self):
        """Display startup header"""
        print(f"\n{Fore.CYAN}{'═' * 80}{Style.RESET_ALL}")
        print(f"{Style.BRIGHT}{Fore.YELLOW}📰 Indian Stock News Scanner Bot 📰{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'═' * 80}{Style.RESET_ALL}\n")
        print(f"{Fore.GREEN}✓{Style.RESET_ALL} Monitoring {len(config.RSS_FEEDS)} RSS feeds")
        print(f"{Fore.GREEN}✓{Style.RESET_ALL} Polling interval: {config.POLLING_INTERVAL} seconds")
        print(f"{Fore.GREEN}✓{Style.RESET_ALL} Sentiment analysis: VADER (customized for Indian market)")
        print(f"{Fore.GREEN}✓{Style.RESET_ALL} Database: {config.DATABASE_PATH}")
        print(f"\n{Fore.YELLOW}Press Ctrl+C to stop{Style.RESET_ALL}\n")
        print(f"{Fore.CYAN}{'─' * 80}{Style.RESET_ALL}\n")
        print(f"{Fore.MAGENTA}Waiting for news...{Style.RESET_ALL}")
    
    def display_statistics(self, stats: dict):
        """Display scanner statistics"""
        print(f"\n{Fore.CYAN}{'═' * 80}{Style.RESET_ALL}")
        print(f"{Style.BRIGHT}📊 Scanner Statistics{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'═' * 80}{Style.RESET_ALL}\n")
        
        print(f"Total news items in database: {stats.get('total_news', 0)}")
        print(f"News items this session: {self.news_count}")
        
        sentiment_dist = stats.get('sentiment_distribution', {})
        if sentiment_dist:
            print(f"\nSentiment distribution:")
            for sentiment, count in sentiment_dist.items():
                color = Fore.GREEN if sentiment == 'POSITIVE' else (Fore.RED if sentiment == 'NEGATIVE' else Fore.YELLOW)
                print(f"  {color}{sentiment}{Style.RESET_ALL}: {count}")
        
        source_dist = stats.get('source_distribution', {})
        if source_dist:
            print(f"\nTop sources:")
            for source, count in list(source_dist.items())[:5]:
                print(f"  {Fore.BLUE}{source}{Style.RESET_ALL}: {count}")
        
        print(f"\n{Fore.CYAN}{'─' * 80}{Style.RESET_ALL}\n")


def main():
    """Main entry point"""
    display = NewsDisplay()
    scanner = None
    
    def signal_handler(sig, frame):
        """Handle Ctrl+C gracefully"""
        print(f"\n\n{Fore.YELLOW}Shutting down...{Style.RESET_ALL}")
        if scanner:
            scanner.stop()
            stats = scanner.get_statistics()
            display.display_statistics(stats)
        print(f"{Fore.GREEN}Goodbye!{Style.RESET_ALL}\n")
        sys.exit(0)
    
    # Register signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        # Display header
        display.display_header()
        
        # Create and start scanner with display callback
        scanner = NewsScanner(on_news_callback=display.display_news)
        
        # Perform initial scan
        logger.info("Performing initial scan...")
        scanner.scan_once()
        
        # Start continuous scanning
        scanner.start()
        
        # Keep main thread alive (Windows-compatible)
        while True:
            time.sleep(1)
    
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\n{Fore.RED}Error: {e}{Style.RESET_ALL}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
