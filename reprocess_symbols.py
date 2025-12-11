"""
Reprocess existing news articles to fix symbol extraction using context-aware logic
"""
import sqlite3
import logging
from symbol_extractor import SymbolExtractor
import config

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def reprocess_symbols():
    """Reprocess all articles in the database to extract symbols with new context-aware logic"""
    
    conn = sqlite3.connect(config.DATABASE_PATH)
    cursor = conn.cursor()
    
    # Get all articles
    cursor.execute("SELECT id, title, content FROM news_items")
    articles = cursor.fetchall()
    
    logger.info(f"Found {len(articles)} articles to reprocess")
    
    extractor = SymbolExtractor()
    updated_count = 0
    
    for article_id, title, content in articles:
        # Re-extract symbols with new context-aware logic
        new_symbols = extractor.extract_symbols(title or "", content or "")
        symbols_str = ",".join(new_symbols) if new_symbols else ""
        
        # Update the database
        cursor.execute(
            "UPDATE news_items SET symbols = ? WHERE id = ?",
            (symbols_str, article_id)
        )
        updated_count += 1
        
        if updated_count % 50 == 0:
            logger.info(f"Processed {updated_count}/{len(articles)} articles...")
    
    conn.commit()
    
    # Show statistics
    cursor.execute("SELECT COUNT(*) FROM news_items WHERE symbols LIKE '%BTC%' OR symbols LIKE '%GMP%'")
    crypto_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM news_items WHERE symbols != ''")
    with_symbols = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM news_items")
    total = cursor.fetchone()[0]
    
    conn.close()
    
    logger.info(f"\n{'='*60}")
    logger.info(f"Reprocessing complete!")
    logger.info(f"{'='*60}")
    logger.info(f"Total articles: {total}")
    logger.info(f"Articles with symbols: {with_symbols}")
    logger.info(f"Articles with BTC/GMP: {crypto_count}")
    logger.info(f"{'='*60}\n")

if __name__ == "__main__":
    logger.info("Starting symbol reprocessing...")
    reprocess_symbols()
    logger.info("Done!")
