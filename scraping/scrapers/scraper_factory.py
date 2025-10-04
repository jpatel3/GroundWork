from .base_scraper import ScraperFactory
from .hunterdon_scraper import HunterdonAgendaScraper
from .generic_scraper import GenericScraper

# Register available scrapers
ScraperFactory.register_scraper('HunterdonAgendaScraper', HunterdonAgendaScraper)
ScraperFactory.register_scraper('GenericScraper', GenericScraper)
