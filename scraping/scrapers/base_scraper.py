from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import logging
from datetime import datetime, date, timedelta
import re

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Base class for all municipal scrapers"""
    
    def __init__(self, source, job, config=None):
        self.source = source
        self.job = job
        self.config = config or {}
        self.session = self._create_session()
        
    def _create_session(self):
        """Create a requests session with appropriate headers"""
        import requests
        session = requests.Session()
        session.headers.update({
            'User-Agent': self.config.get('user_agent', 
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
        })
        return session
    
    @abstractmethod
    def scrape(self) -> Dict:
        """Main scraping method - must be implemented by subclasses"""
        pass
    
    def _get_page(self, url: str) -> Optional['BeautifulSoup']:
        """Fetch and parse a web page"""
        try:
            import time
            time.sleep(self.config.get('delay_between_requests', 1.0))
            
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            from bs4 import BeautifulSoup
            return BeautifulSoup(response.content, 'html.parser')
        except Exception as e:
            logger.error(f"Failed to fetch {url}: {str(e)}")
            return None
    
    def _extract_date(self, date_text: str, formats: List[str] = None) -> Optional[date]:
        """Extract date from text using provided formats"""
        if not formats:
            formats = ['%b%d, %Y', '%b %d, %Y', '%m/%d/%Y', '%Y-%m-%d']
        
        # Clean the date text
        date_text = date_text.strip()
        
        for fmt in formats:
            try:
                return datetime.strptime(date_text, fmt).date()
            except ValueError:
                continue
        
        # Try regex patterns as fallback
        date_patterns = [
            r'(\w+\d{1,2}, \d{4})',  # "Sep15, 2025"
            r'(\w+ \d{1,2}, \d{4})',  # "Jan 1, 2023"
            r'(\d{1,2}/\d{1,2}/\d{4})',  # "1/1/2023"
            r'(\d{4}-\d{2}-\d{2})',  # "2023-01-01"
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, date_text)
            if match:
                try:
                    date_str = match.group(1)
                    for fmt in ['%b%d, %Y', '%b %d, %Y', '%m/%d/%Y', '%Y-%m-%d']:
                        try:
                            return datetime.strptime(date_str, fmt).date()
                        except ValueError:
                            continue
                except:
                    continue
        
        return None
    
    def _is_recent_meeting(self, meeting_date: date, days_lookback: int = 30) -> bool:
        """Check if meeting is within the lookback period"""
        if not meeting_date:
            return False
        
        cutoff_date = datetime.now().date() - timedelta(days=days_lookback)
        return meeting_date >= cutoff_date
    
    def _extract_dollar_amounts(self, text: str) -> List[str]:
        """Extract dollar amounts from text"""
        pattern = r'\$[\d,]+(?:\.\d{2})?'
        return re.findall(pattern, text)
    
    def _extract_company_names(self, text: str) -> List[str]:
        """Extract company names from text"""
        pattern = r'[A-Z][a-z]+ (?:Inc|LLC|Corp|Company|Associates|Group|Partners)'
        return re.findall(pattern, text)
    
    def _extract_project_keywords(self, text: str) -> List[str]:
        """Extract project-related keywords from text"""
        keywords = ['construction', 'renovation', 'infrastructure', 'development', 
                   'zoning', 'permit', 'contract', 'award', 'budget', 'capital']
        found = []
        for keyword in keywords:
            if keyword.lower() in text.lower():
                found.append(keyword)
        return found


class ScraperFactory:
    """Factory for creating scraper instances based on source configuration"""
    
    _scrapers = {}
    
    @classmethod
    def register_scraper(cls, name: str, scraper_class):
        """Register a scraper class"""
        cls._scrapers[name] = scraper_class
    
    @classmethod
    def create_scraper(cls, source, job, config=None):
        """Create a scraper instance based on source configuration"""
        scraper_class_name = source.scraper_class
        
        if scraper_class_name in cls._scrapers:
            scraper_class = cls._scrapers[scraper_class_name]
            return scraper_class(source, job, config)
        else:
            # Fallback to generic scraper
            from .generic_scraper import GenericScraper
            return GenericScraper(source, job, config)
    
    @classmethod
    def get_available_scrapers(cls):
        """Get list of available scraper classes"""
        return list(cls._scrapers.keys())
