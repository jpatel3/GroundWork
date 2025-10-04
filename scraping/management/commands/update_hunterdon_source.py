from django.core.management.base import BaseCommand
from scraping.models import ScrapingSource, WebsiteStructure, CountyScrapingProfile


class Command(BaseCommand):
    help = 'Update Hunterdon County source to use new scalable structure'

    def handle(self, *args, **options):
        self.stdout.write('Updating Hunterdon County source configuration...')
        
        # Get the Hunterdon source
        try:
            source = ScrapingSource.objects.get(name='Hunterdon County Agenda Center')
        except ScrapingSource.DoesNotExist:
            self.stdout.write(
                self.style.ERROR('Hunterdon County source not found. Run setup_hunterdon first.')
            )
            return
        
        # Update source to use new structure
        source.scraper_class = 'HunterdonAgendaScraper'
        source.scraping_config = {
            'structure': 'civicplus_agenda_center',
            'only_latest_meetings': True,
            'days_lookback': 30,
            'max_meetings_per_scrape': 20,
            'extract_dollar_amounts': True,
            'extract_company_names': True,
            'extract_project_keywords': True,
        }
        source.save()
        
        self.stdout.write(f'Updated source: {source.name}')
        self.stdout.write(f'Scraper class: {source.scraper_class}')
        self.stdout.write(f'Configuration: {source.scraping_config}')
        
        # Check if county profile exists
        try:
            profile = CountyScrapingProfile.objects.get(county=source.municipality.county)
            self.stdout.write(f'Found county profile: {profile}')
        except CountyScrapingProfile.DoesNotExist:
            self.stdout.write(
                self.style.WARNING('No county profile found. Run setup_website_structures first.')
            )
        
        self.stdout.write(
            self.style.SUCCESS('Hunterdon County source updated successfully!')
        )
