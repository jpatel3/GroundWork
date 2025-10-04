from .base_scraper import BaseScraper
from typing import Dict, List, Optional
import logging
from urllib.parse import urljoin, urlparse
from datetime import datetime, date, timedelta
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class HunterdonAgendaScraper(BaseScraper):
    """Scraper for Hunterdon County Agenda Center"""
    
    BASE_URL = "https://www.co.hunterdon.nj.us/AgendaCenter"
    
    def __init__(self, source, job, config=None):
        super().__init__(source, job, config)
        self.BASE_URL = source.base_url
        
    def scrape(self) -> Dict:
        """Main scraping method - focuses on latest meetings only"""
        results = {
            'items_found': 0,
            'items_processed': 0,
            'items_saved': 0
        }
        
        try:
            # Get the main agenda center page
            main_page = self._get_page(self.BASE_URL)
            if not main_page:
                return results
            
            # Extract all board/commission sections
            boards = self._extract_boards(main_page)
            logger.info(f"Found {len(boards)} boards/commissions")
            
            # Configuration for latest meetings only
            days_lookback = self.config.get('days_lookback', 30)
            max_meetings = self.config.get('max_meetings_per_scrape', 20)
            
            all_meetings = []
            
            for board_name, board_data in boards.items():
                logger.info(f"Processing board: {board_name}")
                
                # Get meetings for this board
                meetings = self._extract_board_meetings(board_name, board_data)
                
                # Filter for recent meetings only
                recent_meetings = [
                    m for m in meetings 
                    if self._is_recent_meeting(m.get('date'), days_lookback)
                ]
                
                all_meetings.extend(recent_meetings)
                logger.info(f"Found {len(recent_meetings)} recent meetings for {board_name}")
            
            # Sort by date (newest first) and limit
            all_meetings.sort(key=lambda x: x.get('date') or date.min, reverse=True)
            all_meetings = all_meetings[:max_meetings]
            
            results['items_found'] = len(all_meetings)
            
            # Process each meeting
            for meeting in all_meetings:
                try:
                    self._process_meeting(meeting)
                    results['items_processed'] += 1
                    results['items_saved'] += 1
                except Exception as e:
                    logger.error(f"Failed to process meeting: {str(e)}")
                    continue
            
            logger.info(f"Scraping completed: {results['items_saved']} meetings saved")
            return results
            
        except Exception as e:
            logger.error(f"Scraping failed: {str(e)}")
            raise e
    
    
    def _extract_boards(self, soup: BeautifulSoup) -> Dict:
        """Extract all board/commission sections from the main page"""
        boards = {}
        
        # Look for board sections - they appear to be in tables
        tables = soup.find_all('table')
        logger.info(f"Found {len(tables)} tables on the page")
        
        for i, table in enumerate(tables):
            # Check if this table contains board data
            rows = table.find_all('tr')
            if len(rows) < 2:  # Skip tables with no data rows
                continue
                
            # Look for board name in headers or first row
            board_name = self._extract_board_name(table)
            if not board_name:
                # Try to get board name from previous elements
                prev_element = table.find_previous(['h2', 'h3', 'h4', 'strong'])
                if prev_element:
                    board_name = prev_element.get_text(strip=True)
                else:
                    board_name = f"Board {i+1}"  # Fallback name
            
            logger.info(f"Processing board: {board_name}")
            
            # Extract meeting data from this table
            meetings_data = self._extract_meetings_from_table(table)
            if meetings_data:
                boards[board_name] = {
                    'table': table,
                    'meetings': meetings_data
                }
                logger.info(f"Found {len(meetings_data)} meetings for {board_name}")
            else:
                logger.info(f"No meetings found for {board_name}")
        
        return boards
    
    def _extract_board_name(self, table) -> Optional[str]:
        """Extract board name from table"""
        # Look for board name in various places
        # Check for h2, h3, or strong tags before the table
        prev_element = table.find_previous(['h2', 'h3', 'h4', 'strong'])
        if prev_element:
            return prev_element.get_text(strip=True)
        
        # Check first row for board name
        first_row = table.find('tr')
        if first_row:
            first_cell = first_row.find(['th', 'td'])
            if first_cell:
                text = first_cell.get_text(strip=True)
                if 'meeting' in text.lower() or 'agenda' in text.lower():
                    return text
        
        return None
    
    def _extract_meetings_from_table(self, table) -> List[Dict]:
        """Extract meeting data from a table"""
        meetings = []
        rows = table.find_all('tr')
        
        logger.info(f"Processing table with {len(rows)} rows")
        
        for i, row in enumerate(rows[1:], 1):  # Skip header row
            cells = row.find_all(['td', 'th'])
            if len(cells) < 2:  # Need at least date and agenda columns
                logger.info(f"Row {i} has only {len(cells)} cells, skipping")
                continue
            
            meeting_data = self._extract_meeting_from_row(cells)
            if meeting_data:
                meetings.append(meeting_data)
                logger.info(f"Extracted meeting: {meeting_data.get('date', 'No date')}")
            else:
                logger.info(f"Row {i} did not yield meeting data")
        
        return meetings
    
    def _extract_meeting_from_row(self, cells) -> Optional[Dict]:
        """Extract meeting data from a table row"""
        try:
            meeting = {}
            
            # First cell usually contains the date
            date_cell = cells[0]
            date_text = date_cell.get_text(strip=True)
            meeting['date'] = self._extract_date(date_text)
            
            logger.info(f"Date cell text: '{date_text}' -> parsed date: {meeting['date']}")
            
            # Look for agenda link
            agenda_link = date_cell.find('a', href=True)
            if agenda_link:
                meeting['agenda_url'] = urljoin(self.BASE_URL, agenda_link['href'])
                meeting['agenda_title'] = agenda_link.get_text(strip=True)
                logger.info(f"Found agenda link: {meeting['agenda_url']}")
            
            # Look for minutes link (usually in second cell)
            if len(cells) > 1:
                minutes_cell = cells[1]
                minutes_link = minutes_cell.find('a', href=True)
                if minutes_link:
                    meeting['minutes_url'] = urljoin(self.BASE_URL, minutes_link['href'])
                    meeting['minutes_title'] = minutes_link.get_text(strip=True)
                    logger.info(f"Found minutes link: {meeting['minutes_url']}")
            
            # Look for download links (usually in last cell)
            if len(cells) > 2:
                download_cell = cells[-1]
                download_links = download_cell.find_all('a', href=True)
                meeting['download_links'] = []
                for link in download_links:
                    meeting['download_links'].append({
                        'url': urljoin(self.BASE_URL, link['href']),
                        'text': link.get_text(strip=True),
                        'type': self._determine_file_type(link['href'])
                    })
            
            # Return meeting even if no date - we can still process it
            return meeting
            
        except Exception as e:
            logger.error(f"Failed to extract meeting from row: {str(e)}")
            return None
    
    
    def _determine_file_type(self, url: str) -> str:
        """Determine file type from URL"""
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
    
    def _extract_board_meetings(self, board_name: str, board_data: Dict) -> List[Dict]:
        """Extract meetings for a specific board"""
        meetings = []
        
        for meeting in board_data.get('meetings', []):
            meeting['board_name'] = board_name
            meetings.append(meeting)
        
        return meetings
    
    def _process_meeting(self, meeting: Dict):
        """Process and save a meeting"""
        from ..models import ScrapedDocument
        
        # Convert date to string for JSON serialization
        meeting_data = meeting.copy()
        if meeting_data.get('date'):
            meeting_data['date'] = meeting_data['date'].isoformat()
        
        # Create or update meeting record
        document = ScrapedDocument.objects.create(
            job=self.job,
            source_url=meeting.get('agenda_url', ''),
            title=meeting.get('agenda_title', f"{meeting.get('board_name', 'Unknown')} Meeting"),
            document_type='agenda',
            meeting_date=meeting.get('date'),
            board_commission=meeting.get('board_name', ''),
            file_url=meeting.get('agenda_url', ''),
            file_type=self._determine_file_type(meeting.get('agenda_url', '')),
            raw_content=str(meeting),  # Store raw meeting data
            extracted_data=meeting_data
        )
        
        # If there are minutes, create a separate document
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
