# GroundWork - Municipal Intelligence Platform

A comprehensive platform for tracking and analyzing municipal economic opportunities in New Jersey.

## Overview

GroundWork transforms fragmented public meeting data from New Jersey municipalities into actionable economic intelligence for investors, developers, and businesses.

## Features

- **Data Collection**: Automated scraping of municipal meeting agendas and minutes
- **Intelligence Extraction**: AI-powered extraction of economic opportunities
- **Real-time Analytics**: Dashboard with trends and insights
- **Alert System**: Custom notifications for specific criteria
- **Search & Filter**: Advanced search across all data
- **API Access**: RESTful API for data integration

## Technology Stack

### Backend
- **Django 4.2.7** - Web framework
- **PostgreSQL** - Primary database
- **Redis** - Caching and message queue
- **Celery** - Background task processing
- **Django REST Framework** - API development

### Frontend
- **React 18** - User interface
- **TypeScript** - Type safety
- **Material-UI** - Component library
- **React Query** - Data fetching
- **Recharts** - Data visualization

### Data Processing
- **Scrapy** - Web scraping
- **OpenAI API** - LLM-based extraction
- **BeautifulSoup** - HTML parsing
- **PyPDF2** - PDF processing

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- PostgreSQL 13+
- Redis 6+

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd GroundWork
   ```

2. **Set up Python environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

4. **Set up database**
   ```bash
   python manage.py migrate
   python manage.py loaddata initial_data.json
   python manage.py load_nj_counties
   ```

5. **Set up scraping system**
   ```bash
   python manage.py setup_hunterdon
   python manage.py setup_website_structures
   python manage.py update_hunterdon_source
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Set up frontend**
   ```bash
   cd frontend
   npm install
   ```

### Running the Application

#### Development Mode

1. **Start Redis** (in a separate terminal)
   ```bash
   redis-server
   ```

2. **Start Celery worker** (in a separate terminal)
   ```bash
   celery -A groundwork worker -l info
   ```

3. **Start Django server**
   ```bash
   python manage.py runserver
   ```

4. **Start React frontend** (in a separate terminal)
   ```bash
   cd frontend
   npm start
   ```

5. **Test the scraper** (optional)
   ```bash
   python manage.py shell -c "
   from scraping.tasks import start_scraping_job
   result = start_scraping_job.delay(1)
   print(f'Scraping job started: {result.id}')
   print('Check Django admin at http://localhost:8000/admin/scraping/')
   "
   ```

#### Docker Compose

```bash
docker-compose up --build
```

This will start all services:
- Backend API: http://localhost:8000
- Frontend: http://localhost:3000
- PostgreSQL: localhost:5432
- Redis: localhost:6379

## API Documentation

The API is available at `http://localhost:8000/api/` with the following endpoints:

### Municipalities
- `GET /api/municipalities/` - List municipalities
- `GET /api/municipalities/{id}/` - Get municipality details
- `GET /api/municipalities/{id}/meetings/` - Get municipality meetings
- `GET /api/municipalities/{id}/opportunities/` - Get municipality opportunities

### Meetings
- `GET /api/meetings/` - List meetings
- `GET /api/meetings/upcoming/` - Get upcoming meetings
- `GET /api/meetings/recent/` - Get recent meetings
- `GET /api/meetings/{id}/documents/` - Get meeting documents

### Opportunities
- `GET /api/opportunities/` - List opportunities
- `GET /api/opportunities/high-value/` - Get high-value opportunities
- `GET /api/opportunities/recent/` - Get recent opportunities
- `POST /api/opportunities/{id}/view/` - Record opportunity view

### Analytics
- `GET /api/analytics/dashboard/summary/` - Get dashboard summary
- `GET /api/analytics/activity-index/` - Get economic activity index
- `GET /api/analytics/sector-analysis/` - Get sector analysis

### Scraping
- `GET /api/scraping/sources/` - List scraping sources
- `GET /api/scraping/sources/{id}/` - Get source details
- `POST /api/scraping/sources/{id}/start_scraping/` - Start scraping job
- `GET /api/scraping/jobs/` - List scraping jobs
- `GET /api/scraping/documents/` - List scraped documents
- `GET /api/scraping/rules/` - List extraction rules

## Data Models

### Core Entities
- **Municipality**: Towns, cities, and counties
- **Meeting**: Public meetings with agendas and minutes
- **Opportunity**: Economic opportunities extracted from meetings
- **Company**: Companies mentioned in municipal documents
- **Project**: Infrastructure and development projects

### Key Relationships
- Municipality → Meetings (1:many)
- Meeting → Documents (1:many)
- Document → Opportunities (1:many)
- Opportunity → Company (many:many)
- Opportunity → Project (1:1)

## Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Settings
DB_NAME=groundwork
DB_USER=postgres
DB_PASSWORD=your-password-here
DB_HOST=localhost
DB_PORT=5432

# Redis Settings
REDIS_URL=redis://localhost:6379/0

# OpenAI Settings
OPENAI_API_KEY=your-openai-api-key-here
```

### Scraping Configuration

The platform includes a sophisticated, scalable scraping system that can handle multiple counties and website structures.

#### Current Implementation

**Hunterdon County** is fully integrated and working:
- ✅ **15 recent meetings** scraped successfully
- ✅ **16 boards/commissions** monitored
- ✅ **Latest meetings only** (last 30 days)
- ✅ **Date parsing** working correctly
- ✅ **Agenda and minutes** extraction

#### Running the Scraper

1. **Set up Hunterdon County** (already done):
   ```bash
   python manage.py setup_hunterdon
   python manage.py setup_website_structures
   python manage.py update_hunterdon_source
   ```

2. **Test the scraper**:
   ```bash
   python manage.py shell -c "
   from scraping.tasks import start_scraping_job
   result = start_scraping_job.delay(1)
   print(f'Job started: {result.id}')
   "
   ```

3. **View results**:
   - Django Admin: http://localhost:8000/admin/scraping/
   - API: http://localhost:8000/api/scraping/documents/

#### Adding New Counties

The system is designed to be easily scalable to all NJ counties:

1. **Create county profile**:
   ```bash
   python manage.py shell -c "
   from municipalities.models import County
   from scraping.models import CountyScrapingProfile, WebsiteStructure
   
   # Create new county
   county = County.objects.create(name='Bergen', code='BER', ...)
   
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

2. **Create scraping source**:
   ```bash
   python manage.py shell -c "
   from scraping.models import ScrapingSource
   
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

#### Website Structure Support

The system supports multiple municipal website platforms:

- **CivicPlus Agenda Center** (like Hunterdon County)
- **WordPress Municipal Sites**
- **Drupal Municipal Sites**
- **Custom scrapers** for unique structures

#### Scraping Features

- **Latest meetings only** - Focuses on recent, relevant data
- **Configurable limits** - Max meetings per scrape run
- **Smart date parsing** - Handles various date formats
- **Board filtering** - Only monitors specified boards/commissions
- **Data extraction** - Automatically extracts dollar amounts, company names, project keywords
- **Error handling** - Robust error handling and logging
- **Rate limiting** - Respectful scraping with delays

#### Monitoring Scraping

Check scraping status and results:

```bash
# View recent scraping jobs
python manage.py shell -c "
from scraping.models import ScrapingJob
jobs = ScrapingJob.objects.all()[:5]
for job in jobs:
    print(f'{job.source.name}: {job.status} - {job.items_saved} items saved')
"

# View scraped documents
python manage.py shell -c "
from scraping.models import ScrapedDocument
docs = ScrapedDocument.objects.filter(is_processed=True)[:5]
for doc in docs:
    print(f'{doc.title} - {doc.meeting_date} - {doc.document_type}')
"
```

## Development

### Adding New Municipalities

1. Use the admin panel to add new municipalities
2. Configure scraping settings
3. Test the scraping pipeline
4. Monitor data quality

### Customizing Data Extraction

The LLM-based extraction can be customized by modifying the prompts in the data processing tasks. Key areas:

- Entity extraction patterns
- Classification rules
- Confidence scoring
- Data validation

### Adding New Opportunity Types

1. Update the `OPPORTUNITY_TYPES` choices in the models
2. Add extraction patterns for the new type
3. Update the frontend filters and displays
4. Test with sample data

## Deployment

### Production Checklist

- [ ] Set `DEBUG=False` in production
- [ ] Configure proper database credentials
- [ ] Set up Redis for production
- [ ] Configure static file serving
- [ ] Set up SSL certificates
- [ ] Configure backup strategy
- [ ] Set up monitoring and logging
- [ ] Configure rate limiting
- [ ] Set up API authentication

### Recommended Production Setup

- **Web Server**: Nginx + Gunicorn
- **Database**: PostgreSQL with read replicas
- **Cache**: Redis Cluster
- **Background Tasks**: Celery with Redis broker
- **File Storage**: AWS S3 or similar
- **Monitoring**: Sentry for error tracking
- **Logging**: ELK Stack or similar

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

## Roadmap

### Phase 1 (Current) ✅ COMPLETED
- [x] Basic data collection
- [x] Core API development
- [x] React frontend
- [x] Basic analytics
- [x] **Advanced scraping pipeline** - Scalable architecture for all NJ counties
- [x] **Hunterdon County integration** - Working scraper with latest meetings focus
- [x] **Configurable website structures** - Support for CivicPlus, WordPress, Drupal
- [x] **County-specific profiles** - Easy setup for new counties

### Phase 2 (Next)
- [ ] ML-based opportunity scoring
- [ ] Real-time notifications
- [ ] Mobile app
- [ ] Additional NJ counties (Bergen, Middlesex, Morris, Passaic, Monmouth)

### Phase 3 (Future)
- [ ] Multi-state support
- [ ] Advanced analytics
- [ ] API marketplace
- [ ] Enterprise features
