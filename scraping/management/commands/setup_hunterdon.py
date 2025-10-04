from django.core.management.base import BaseCommand
from municipalities.models import County, Municipality
from scraping.models import ScrapingSource, ScrapingRule


class Command(BaseCommand):
    help = 'Set up Hunterdon County and Flemington Township for scraping'

    def handle(self, *args, **options):
        self.stdout.write('Setting up Hunterdon County scraping sources...')
        
        # Create or get Hunterdon County
        county, created = County.objects.get_or_create(
            name='Hunterdon',
            defaults={
                'code': 'HUN',
                'population': 128349,
                'area_sq_miles': 437.13,
                'website_url': 'https://www.co.hunterdon.nj.us/'
            }
        )
        
        if created:
            self.stdout.write(f'Created county: {county.name}')
        else:
            self.stdout.write(f'Found existing county: {county.name}')
        
        # Create or get Flemington Borough
        municipality, created = Municipality.objects.get_or_create(
            name='Flemington',
            county=county,
            defaults={
                'municipality_type': 'borough',
                'population': 4600,
                'area_sq_miles': 1.2,
                'website_url': 'https://www.co.hunterdon.nj.us/',
                'email': 'info@co.hunterdon.nj.us',
                'phone': '(908) 788-1200',
                'address': '71 Main Street, Flemington, NJ 08822',
                'latitude': 40.5076,
                'longitude': -74.8596,
                'meeting_schedule': {
                    'type': 'twice_monthly',
                    'days': ['1st Wednesday', '3rd Wednesday'],
                    'time': '7:00 PM',
                    'location': 'Hunterdon County Administration Building'
                },
                'agenda_url_pattern': 'https://www.co.hunterdon.nj.us/AgendaCenter',
                'minutes_url_pattern': 'https://www.co.hunterdon.nj.us/AgendaCenter'
            }
        )
        
        if created:
            self.stdout.write(f'Created municipality: {municipality.name}')
        else:
            self.stdout.write(f'Found existing municipality: {municipality.name}')
        
        # Create Hunterdon County Agenda Center scraping source
        source, created = ScrapingSource.objects.get_or_create(
            name='Hunterdon County Agenda Center',
            defaults={
                'base_url': 'https://www.co.hunterdon.nj.us/AgendaCenter',
                'municipality': municipality,
                'source_type': 'agenda_center',
                'is_active': True,
                'scraping_config': {
                    'frequency_hours': 24,  # Scrape daily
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
                    'document_types': ['agenda', 'minutes'],
                    'file_types': ['PDF', 'HTML'],
                    'date_range_days': 30  # Look back 30 days
                }
            }
        )
        
        if created:
            self.stdout.write(f'Created scraping source: {source.name}')
        else:
            self.stdout.write(f'Found existing scraping source: {source.name}')
        
        # Create extraction rules for the Hunterdon scraper
        rules_data = [
            {
                'name': 'Extract Meeting Date',
                'rule_type': 'regex',
                'selector': r'(\w+ \d{1,2}, \d{4})',
                'target_field': 'meeting_date',
                'priority': 10
            },
            {
                'name': 'Extract Board Name',
                'rule_type': 'xpath',
                'selector': '//h2 | //h3 | //strong[contains(text(), "Meeting")]',
                'target_field': 'board_name',
                'priority': 9
            },
            {
                'name': 'Extract Agenda URL',
                'rule_type': 'xpath',
                'selector': '//a[contains(@href, "Agenda")]/@href',
                'target_field': 'agenda_url',
                'priority': 8
            },
            {
                'name': 'Extract Minutes URL',
                'rule_type': 'xpath',
                'selector': '//a[contains(@href, "Minutes")]/@href',
                'target_field': 'minutes_url',
                'priority': 7
            },
            {
                'name': 'Extract Document Title',
                'rule_type': 'xpath',
                'selector': '//a[contains(@href, "Agenda")]/text()',
                'target_field': 'document_title',
                'priority': 6
            },
            {
                'name': 'Extract Dollar Amounts',
                'rule_type': 'regex',
                'selector': r'\$[\d,]+(?:\.\d{2})?',
                'target_field': 'dollar_amounts',
                'priority': 5
            },
            {
                'name': 'Extract Company Names',
                'rule_type': 'regex',
                'selector': r'[A-Z][a-z]+ (?:Inc|LLC|Corp|Company|Associates|Group|Partners)',
                'target_field': 'company_names',
                'priority': 4
            },
            {
                'name': 'Extract Project Types',
                'rule_type': 'regex',
                'selector': r'(?:construction|renovation|infrastructure|development|zoning|permit|contract|award)',
                'target_field': 'project_keywords',
                'priority': 3
            }
        ]
        
        for rule_data in rules_data:
            rule, created = ScrapingRule.objects.get_or_create(
                name=rule_data['name'],
                source=source,
                defaults={
                    'rule_type': rule_data['rule_type'],
                    'selector': rule_data['selector'],
                    'target_field': rule_data['target_field'],
                    'priority': rule_data['priority'],
                    'is_active': True
                }
            )
            
            if created:
                self.stdout.write(f'Created rule: {rule.name}')
            else:
                self.stdout.write(f'Found existing rule: {rule.name}')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully set up Hunterdon County scraping with {len(rules_data)} extraction rules'
            )
        )
        
        # Display next steps
        self.stdout.write('\nNext steps:')
        self.stdout.write('1. Run migrations: python manage.py migrate')
        self.stdout.write('2. Start Celery worker: celery -A groundwork worker --loglevel=info')
        self.stdout.write('3. Start Celery beat: celery -A groundwork beat --loglevel=info')
        self.stdout.write('4. Test scraping: python manage.py shell -c "from scraping.tasks import start_scraping_job; start_scraping_job.delay(1)"')
        self.stdout.write('5. View results in Django admin: http://localhost:8000/admin/')
