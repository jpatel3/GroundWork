from .base_scraper import BaseScraper
from typing import Dict, List, Optional
import logging
from urllib.parse import urljoin

logger = logging.getLogger(__name__)


class GenericScraper(BaseScraper):
    """Generic scraper that works with configurable website structures"""
    
    def scrape(self) -> Dict:
        """Main scraping method using website structure configuration"""
        results = {
            'items_found': 0,
            'items_processed': 0,
            'items_saved': 0
        }
        
        try:
            # Get website structure configuration
            structure_config = self._get_structure_config()
            if not structure_config:
                logger.error("No website structure configuration found")
                return results
            
            # Get the main page
            main_page = self._get_page(self.source.base_url)
            if not main_page:
                return results
            
            # Extract meetings using structure configuration
            meetings = self._extract_meetings_with_config(main_page, structure_config)
            results['items_found'] = len(meetings)
            
            # Process each meeting
            for meeting in meetings:
                try:
                    self._process_meeting(meeting)
                    results['items_processed'] += 1
                    results['items_saved'] += 1
                except Exception as e:
                    logger.error(f"Failed to process meeting: {str(e)}")
                    continue
            
            return results
            
        except Exception as e:
            logger.error(f"Generic scraping failed: {str(e)}")
            raise e
    
    def _get_structure_config(self) -> Optional[Dict]:
        """Get website structure configuration from the source"""
        # Try to get from CountyScrapingProfile first
        try:
            from ..models import CountyScrapingProfile
            profile = CountyScrapingProfile.objects.filter(
                county=self.source.municipality.county,
                is_active=True
            ).first()
            
            if profile and profile.website_structure:
                return self._structure_to_config(profile.website_structure)
        except Exception as e:
            logger.warning(f"Could not get CountyScrapingProfile: {e}")
        
        # Fallback to source scraping_config
        return self.source.scraping_config.get('structure', {})
    
    def _structure_to_config(self, structure) -> Dict:
        """Convert WebsiteStructure model to configuration dict"""
        return {
            'main_page_selector': structure.main_page_selector,
            'board_section_selector': structure.board_section_selector,
            'meeting_table_selector': structure.meeting_table_selector,
            'meeting_row_selector': structure.meeting_row_selector,
            'date_selector': structure.date_selector,
            'agenda_link_selector': structure.agenda_link_selector,
            'minutes_link_selector': structure.minutes_link_selector,
            'board_name_selector': structure.board_name_selector,
            'date_formats': structure.date_formats,
            'next_page_selector': structure.next_page_selector,
            'has_pagination': structure.has_pagination,
            'requires_js': structure.requires_js,
            'delay_between_requests': structure.delay_between_requests,
            'user_agent': structure.user_agent,
        }
    
    def _extract_meetings_with_config(self, soup, config: Dict) -> List[Dict]:
        """Extract meetings using structure configuration"""
        meetings = []
        
        # Find board sections
        board_sections = self._find_elements(soup, config.get('board_section_selector', 'table'))
        
        for section in board_sections:
            # Extract board name
            board_name = self._extract_board_name(section, config)
            
            # Find meeting tables within this section
            meeting_tables = self._find_elements(section, config.get('meeting_table_selector', 'table'))
            
            for table in meeting_tables:
                # Extract meetings from table
                table_meetings = self._extract_meetings_from_table(table, config, board_name)
                meetings.extend(table_meetings)
        
        # Filter for recent meetings if configured
        if self.config.get('only_latest_meetings', True):
            days_lookback = self.config.get('days_lookback', 30)
            meetings = [m for m in meetings if self._is_recent_meeting(m.get('date'), days_lookback)]
        
        # Limit number of meetings if configured
        max_meetings = self.config.get('max_meetings_per_scrape', 50)
        if len(meetings) > max_meetings:
            meetings = meetings[:max_meetings]
        
        return meetings
    
    def _find_elements(self, soup, selector: str) -> List:
        """Find elements using CSS selector or XPath"""
        if not selector:
            return []
        
        try:
            if selector.startswith('//') or selector.startswith('/'):
                # XPath selector
                return soup.xpath(selector)
            else:
                # CSS selector
                return soup.select(selector)
        except Exception as e:
            logger.warning(f"Failed to find elements with selector '{selector}': {e}")
            return []
    
    def _extract_board_name(self, section, config: Dict) -> str:
        """Extract board name from section"""
        board_selector = config.get('board_name_selector', '')
        if board_selector:
            elements = self._find_elements(section, board_selector)
            if elements:
                return elements[0].get_text(strip=True)
        
        # Fallback: look for h2, h3, or strong tags
        for tag in ['h2', 'h3', 'h4', 'strong']:
            element = section.find(tag)
            if element:
                text = element.get_text(strip=True)
                if 'meeting' in text.lower() or 'agenda' in text.lower():
                    return text
        
        return "Unknown Board"
    
    def _extract_meetings_from_table(self, table, config: Dict, board_name: str) -> List[Dict]:
        """Extract meetings from a table using configuration"""
        meetings = []
        
        # Find meeting rows
        row_selector = config.get('meeting_row_selector', 'tr')
        rows = self._find_elements(table, row_selector)
        
        for row in rows[1:]:  # Skip header row
            meeting = self._extract_meeting_from_row(row, config, board_name)
            if meeting:
                meetings.append(meeting)
        
        return meetings
    
    def _extract_meeting_from_row(self, row, config: Dict, board_name: str) -> Optional[Dict]:
        """Extract meeting data from a table row"""
        try:
            meeting = {'board_name': board_name}
            
            # Extract date
            date_selector = config.get('date_selector', 'td:first-child')
            date_elements = self._find_elements(row, date_selector)
            if date_elements:
                date_text = date_elements[0].get_text(strip=True)
                date_formats = config.get('date_formats', ['%b%d, %Y', '%b %d, %Y'])
                meeting['date'] = self._extract_date(date_text, date_formats)
            
            # Extract agenda link
            agenda_selector = config.get('agenda_link_selector', 'a[href*="Agenda"]')
            agenda_elements = self._find_elements(row, agenda_selector)
            if agenda_elements:
                agenda_link = agenda_elements[0]
                meeting['agenda_url'] = urljoin(self.source.base_url, agenda_link.get('href', ''))
                meeting['agenda_title'] = agenda_link.get_text(strip=True)
            
            # Extract minutes link
            minutes_selector = config.get('minutes_link_selector', 'a[href*="Minutes"]')
            minutes_elements = self._find_elements(row, minutes_selector)
            if minutes_elements:
                minutes_link = minutes_elements[0]
                meeting['minutes_url'] = urljoin(self.source.base_url, minutes_link.get('href', ''))
                meeting['minutes_title'] = minutes_link.get_text(strip=True)
            
            # Extract additional data if configured
            if self.config.get('extract_dollar_amounts', True):
                text = row.get_text()
                meeting['dollar_amounts'] = self._extract_dollar_amounts(text)
            
            if self.config.get('extract_company_names', True):
                text = row.get_text()
                meeting['company_names'] = self._extract_company_names(text)
            
            if self.config.get('extract_project_keywords', True):
                text = row.get_text()
                meeting['project_keywords'] = self._extract_project_keywords(text)
            
            return meeting
            
        except Exception as e:
            logger.error(f"Failed to extract meeting from row: {str(e)}")
            return None
    
    def _process_meeting(self, meeting: Dict):
        """Process and save a meeting"""
        from ..models import ScrapedDocument
        
        # Create agenda document
        if meeting.get('agenda_url'):
            ScrapedDocument.objects.create(
                job=self.job,
                source_url=meeting.get('agenda_url', ''),
                title=meeting.get('agenda_title', f"{meeting.get('board_name', 'Unknown')} Meeting"),
                document_type='agenda',
                meeting_date=meeting.get('date'),
                board_commission=meeting.get('board_name', ''),
                file_url=meeting.get('agenda_url', ''),
                file_type=self._determine_file_type(meeting.get('agenda_url', '')),
                raw_content=str(meeting),
                extracted_data=meeting
            )
        
        # Create minutes document if available
        if meeting.get('minutes_url'):
            ScrapedDocument.objects.create(
                job=self.job,
                source_url=meeting.get('minutes_url', ''),
                title=meeting.get('minutes_title', f"{meeting.get('board_name', 'Unknown')} Minutes"),
                document_type='minutes',
                meeting_date=meeting.get('date'),
                board_commission=meeting.get('board_name', ''),
                file_url=meeting.get('minutes_url', ''),
                file_type=self._determine_file_type(meeting.get('minutes_url', '')),
                raw_content=str(meeting),
                extracted_data=meeting
            )
        
        logger.info(f"Saved meeting: {meeting.get('board_name')} - {meeting.get('date')}")
    
    def _determine_file_type(self, url: str) -> str:
        """Determine file type from URL"""
        from urllib.parse import urlparse
        parsed = urlparse(url)
        path = parsed.path.lower()
        
        if path.endswith('.pdf'):
            return 'PDF'
        elif path.endswith('.doc') or path.endswith('.docx'):
            return 'DOC'
        elif path.endswith('.html') or 'html=true' in url:
            return 'HTML'
        else:
            return 'UNKNOWN'
