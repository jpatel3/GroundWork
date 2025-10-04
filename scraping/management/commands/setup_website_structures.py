from django.core.management.base import BaseCommand
from scraping.models import WebsiteStructure, CountyScrapingProfile
from municipalities.models import County


class Command(BaseCommand):
    help = 'Set up website structures and county scraping profiles'

    def handle(self, *args, **options):
        self.stdout.write('Setting up website structures and county profiles...')
        
        # Create CivicPlus Agenda Center structure
        civicplus_structure, created = WebsiteStructure.objects.get_or_create(
            name='CivicPlus Agenda Center',
            defaults={
                'description': 'Standard CivicPlus agenda center structure used by many NJ municipalities',
                'main_page_selector': 'body',
                'board_section_selector': 'table',
                'meeting_table_selector': 'table',
                'meeting_row_selector': 'tr',
                'date_selector': 'td:first-child',
                'agenda_link_selector': 'a[href*="Agenda"]',
                'minutes_link_selector': 'a[href*="Minutes"]',
                'board_name_selector': 'h2, h3, h4, strong',
                'date_formats': ['%b%d, %Y', '%b %d, %Y', '%m/%d/%Y'],
                'has_pagination': False,
                'requires_js': False,
                'delay_between_requests': 1.0,
                'user_agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
        )
        
        if created:
            self.stdout.write(f'Created website structure: {civicplus_structure.name}')
        else:
            self.stdout.write(f'Found existing website structure: {civicplus_structure.name}')
        
        # Create Hunterdon County profile
        hunterdon_county = County.objects.get(name='Hunterdon')
        
        hunterdon_profile, created = CountyScrapingProfile.objects.get_or_create(
            county=hunterdon_county,
            website_structure=civicplus_structure,
            defaults={
                'base_urls': ['https://www.co.hunterdon.nj.us/AgendaCenter'],
                'boards_to_monitor': [
                    'Board of County Commissioners',
                    'Planning Board',
                    'Transportation Advisory Committee',
                    'Youth Services Commission',
                    'Shade Tree Commission',
                    'County Agriculture Development Board',
                    'Comprehensive Emergency Assistance Systems Committee',
                    'Construction Board of Appeals',
                    'Human Services Advisory Council',
                    'Mental Health Board',
                    'Open Space Advisory Committee',
                    'Professional Advisory Committees',
                ],
                'scraping_frequency_hours': 24,
                'max_meetings_per_scrape': 20,
                'only_latest_meetings': True,
                'days_lookback': 30,
                'extract_dollar_amounts': True,
                'extract_company_names': True,
                'extract_project_keywords': True,
            }
        )
        
        if created:
            self.stdout.write(f'Created county profile: {hunterdon_profile}')
        else:
            self.stdout.write(f'Found existing county profile: {hunterdon_profile}')
        
        # Create additional website structures for other common platforms
        structures_data = [
            {
                'name': 'WordPress Municipal Site',
                'description': 'Standard WordPress municipal website structure',
                'main_page_selector': '.main-content',
                'board_section_selector': '.meeting-section',
                'meeting_table_selector': 'table',
                'meeting_row_selector': 'tr',
                'date_selector': 'td:first-child',
                'agenda_link_selector': 'a[href*="agenda"]',
                'minutes_link_selector': 'a[href*="minutes"]',
                'board_name_selector': 'h2, h3',
                'date_formats': ['%B %d, %Y', '%b %d, %Y', '%m/%d/%Y'],
                'has_pagination': True,
                'requires_js': False,
                'delay_between_requests': 1.5,
            },
            {
                'name': 'Drupal Municipal Site',
                'description': 'Standard Drupal municipal website structure',
                'main_page_selector': '.content',
                'board_section_selector': '.view-content',
                'meeting_table_selector': 'table',
                'meeting_row_selector': 'tr',
                'date_selector': 'td:first-child',
                'agenda_link_selector': 'a[href*="agenda"]',
                'minutes_link_selector': 'a[href*="minutes"]',
                'board_name_selector': 'h2, h3',
                'date_formats': ['%B %d, %Y', '%b %d, %Y', '%m/%d/%Y'],
                'has_pagination': True,
                'requires_js': False,
                'delay_between_requests': 1.0,
            }
        ]
        
        for structure_data in structures_data:
            structure, created = WebsiteStructure.objects.get_or_create(
                name=structure_data['name'],
                defaults=structure_data
            )
            
            if created:
                self.stdout.write(f'Created website structure: {structure.name}')
            else:
                self.stdout.write(f'Found existing website structure: {structure.name}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully set up {WebsiteStructure.objects.count()} website structures and {CountyScrapingProfile.objects.count()} county profiles'
            )
        )
        
        # Display next steps
        self.stdout.write('\nNext steps:')
        self.stdout.write('1. Run migrations: python manage.py migrate')
        self.stdout.write('2. Update Hunterdon source to use new structure: python manage.py update_hunterdon_source')
        self.stdout.write('3. Test scraping: python manage.py shell -c "from scraping.tasks import start_scraping_job; start_scraping_job.delay(1)"')
