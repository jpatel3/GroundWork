# GroundWork Scraper System

A scalable web scraping system for collecting municipal meeting data from New Jersey counties.

## 🎯 How It Works

### High-Level Architecture

```
Municipal Website → Scraper → Database → API
     ↓              ↓         ↓        ↓
  Hunterdon      Hunterdon   SQLite   REST API
  County Site    Scraper     DB       Endpoints
```

### Key Components

1. **Scrapers** - Extract data from municipal websites
2. **Models** - Store configuration and scraped data
3. **Tasks** - Background jobs for running scrapers
4. **API** - Access scraped data via REST endpoints

## 🚀 Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Database
```bash
python manage.py migrate
python manage.py load_nj_counties
```

### 3. Configure Hunterdon County (Already Done)
```bash
python manage.py setup_hunterdon
python manage.py setup_website_structures
python manage.py update_hunterdon_source
```

### 4. Test the Scraper
```bash
python manage.py shell -c "
from scraping.tasks import start_scraping_job
result = start_scraping_job.delay(1)
print(f'Job started: {result.id}')
"
```

## 📊 Current Status

**Hunterdon County** ✅ **WORKING**
- 15 recent meetings scraped
- 16 boards/commissions monitored
- Latest meetings only (last 30 days)
- Date parsing working perfectly

## 🏗️ Adding New Districts

### Step 1: Create County Profile

```bash
python manage.py shell -c "
from municipalities.models import County
from scraping.models import CountyScrapingProfile, WebsiteStructure

# Create new county
county = County.objects.create(
    name='Bergen',
    code='BER',
    population=950000,
    area_sq_miles=234.0,
    website_url='https://bergencounty.gov'
)

# Create scraping profile
structure = WebsiteStructure.objects.get(name='CivicPlus Agenda Center')
profile = CountyScrapingProfile.objects.create(
    county=county,
    website_structure=structure,
    base_urls=['https://bergencounty.gov/agendas'],
    boards_to_monitor=['Board of Commissioners', 'Planning Board'],
    only_latest_meetings=True,
    days_lookback=30
)
"
```

### Step 2: Create Scraping Source

```bash
python manage.py shell -c "
from scraping.models import ScrapingSource
from municipalities.models import Municipality

# Get the municipality
municipality = Municipality.objects.get(name='Bergen')

# Create scraping source
ScrapingSource.objects.create(
    name='Bergen County Agenda Center',
    base_url='https://bergencounty.gov/agendas',
    municipality=municipality,
    source_type='agenda_center',
    scraper_class='GenericScraper',
    is_active=True
)
"
```

### Step 3: Test New District

```bash
python manage.py shell -c "
from scraping.models import ScrapingSource
from scraping.tasks import start_scraping_job

# Get the new source
source = ScrapingSource.objects.get(name='Bergen County Agenda Center')
print(f'Testing: {source.name}')

# Run scraper
result = start_scraping_job.delay(source.id)
print(f'Job started: {result.id}')
"
```

## 🔧 Website Structure Support

### Supported Platforms

| Platform | Status | Use Case |
|----------|--------|----------|
| **CivicPlus Agenda Center** | ✅ Ready | Hunterdon County, most NJ counties |
| **WordPress Municipal Sites** | ✅ Ready | Custom municipal websites |
| **Drupal Municipal Sites** | ✅ Ready | Government Drupal sites |
| **Custom Scrapers** | 🔧 Extendable | Unique website structures |

### Adding New Website Structure

```bash
python manage.py shell -c "
from scraping.models import WebsiteStructure

WebsiteStructure.objects.create(
    name='Custom Municipal Site',
    description='Custom structure for unique websites',
    main_page_selector='.main-content',
    board_section_selector='.meeting-section',
    meeting_table_selector='table',
    meeting_row_selector='tr',
    date_selector='td:first-child',
    agenda_link_selector='a[href*=\"agenda\"]',
    minutes_link_selector='a[href*=\"minutes\"]',
    board_name_selector='h2, h3',
    date_formats=['%B %d, %Y', '%b %d, %Y'],
    has_pagination=False,
    requires_js=False,
    delay_between_requests=1.0
)
"
```

## 📈 Monitoring & Results

### View Scraping Jobs
```bash
python manage.py shell -c "
from scraping.models import ScrapingJob
jobs = ScrapingJob.objects.all()[:5]
for job in jobs:
    print(f'{job.source.name}: {job.status} - {job.items_saved} items')
"
```

### View Scraped Documents
```bash
python manage.py shell -c "
from scraping.models import ScrapedDocument
docs = ScrapedDocument.objects.filter(is_processed=True)[:5]
for doc in docs:
    print(f'{doc.title} - {doc.meeting_date} - {doc.document_type}')
"
```

### Django Admin
- **Scraping Sources**: http://localhost:8000/admin/scraping/scrapingsource/
- **Scraped Documents**: http://localhost:8000/admin/scraping/scrapeddocument/
- **Scraping Jobs**: http://localhost:8000/admin/scraping/scrapingjob/

## 🔄 Running Scrapers

### Manual Run
```bash
python manage.py shell -c "
from scraping.tasks import start_scraping_job
start_scraping_job.delay(1)  # Source ID
"
```

### With Celery (Background)
```bash
# Start Celery worker
celery -A groundwork worker -l info

# Start Celery beat (scheduler)
celery -A groundwork beat -l info
```

### API Endpoints
- `GET /api/scraping/sources/` - List all sources
- `GET /api/scraping/documents/` - List scraped documents
- `GET /api/scraping/jobs/` - List scraping jobs

## ⚙️ Configuration Options

### County Profile Settings
- `only_latest_meetings` - Only scrape recent meetings (default: True)
- `days_lookback` - How many days back to scrape (default: 30)
- `max_meetings_per_scrape` - Limit meetings per run (default: 20)
- `scraping_frequency_hours` - How often to run (default: 24)

### Website Structure Settings
- `date_formats` - Date parsing patterns
- `delay_between_requests` - Rate limiting (default: 1.0s)
- `requires_js` - Whether site needs JavaScript
- `has_pagination` - Whether to handle pagination

## 🐛 Troubleshooting

### Common Issues

**1. No meetings found**
- Check if website structure selectors are correct
- Verify the website hasn't changed layout
- Test selectors manually in browser dev tools

**2. Date parsing errors**
- Add new date formats to `date_formats` list
- Check if dates are in expected format

**3. Scraper fails to start**
- Ensure Redis is running (for Celery)
- Check if source is active
- Verify base URL is accessible

### Debug Mode
```bash
python manage.py shell -c "
import logging
logging.basicConfig(level=logging.DEBUG)

from scraping.scrapers.scraper_factory import ScraperFactory
from scraping.models import ScrapingSource, ScrapingJob

source = ScrapingSource.objects.get(id=1)
job = ScrapingJob.objects.create(source=source, status='running')
scraper = ScraperFactory.create_scraper(source, job)
results = scraper.scrape()
print(f'Results: {results}')
"
```

## 📚 Next Steps

1. **Add More Counties** - Use the step-by-step guide above
2. **Custom Scrapers** - Create specialized scrapers for unique sites
3. **Data Processing** - Add LLM-based extraction for opportunities
4. **Monitoring** - Set up alerts for scraping failures
5. **Scaling** - Deploy with proper Redis/Celery setup

## 🤝 Contributing

To add a new county:
1. Follow the "Adding New Districts" guide
2. Test thoroughly with the county's website
3. Update this README with any new patterns found
4. Submit a pull request

---

**Need Help?** Check the main README.md or create an issue in the repository.
