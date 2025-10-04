from celery import shared_task
from django.utils import timezone
from .models import ScrapingSource, ScrapingJob, ScrapedDocument
from .scrapers.scraper_factory import ScraperFactory
import logging

logger = logging.getLogger(__name__)


@shared_task
def start_scraping_job(source_id, config=None):
    """Start a scraping job for a specific source"""
    try:
        source = ScrapingSource.objects.get(id=source_id)
        
        # Create job record
        job = ScrapingJob.objects.create(
            source=source,
            status='running',
            started_at=timezone.now(),
            job_config=config or {}
        )
        
        logger.info(f"Starting scraping job {job.id} for source {source.name}")
        
        # Initialize appropriate scraper using factory
        scraper = ScraperFactory.create_scraper(source, job, config)
        
        # Run the scraper
        results = scraper.scrape()
        
        # Update job status
        job.status = 'completed'
        job.completed_at = timezone.now()
        job.items_found = results.get('items_found', 0)
        job.items_processed = results.get('items_processed', 0)
        job.items_saved = results.get('items_saved', 0)
        job.save()
        
        # Update source last scraped time
        source.last_scraped = timezone.now()
        source.save()
        
        logger.info(f"Completed scraping job {job.id}: {job.items_saved} items saved")
        return {
            'job_id': job.id,
            'items_found': job.items_found,
            'items_saved': job.items_saved
        }
        
    except Exception as e:
        logger.error(f"Scraping job failed for source {source_id}: {str(e)}")
        
        # Update job status to failed
        if 'job' in locals():
            job.status = 'failed'
            job.error_message = str(e)
            job.completed_at = timezone.now()
            job.save()
        
        raise e


@shared_task
def process_document_content(document_id):
    """Process a scraped document to extract structured data"""
    try:
        document = ScrapedDocument.objects.get(id=document_id)
        
        # Apply extraction rules
        rules = document.job.source.scrapingrule_set.filter(is_active=True)
        
        extracted_data = {}
        for rule in rules:
            try:
                # Apply rule to extract data
                value = apply_extraction_rule(document, rule)
                if value:
                    extracted_data[rule.target_field] = value
            except Exception as e:
                logger.warning(f"Rule {rule.id} failed: {str(e)}")
                continue
        
        # Update document with extracted data
        document.extracted_data = extracted_data
        document.is_processed = True
        document.save()
        
        logger.info(f"Processed document {document_id} with {len(extracted_data)} fields")
        return extracted_data
        
    except Exception as e:
        logger.error(f"Document processing failed for {document_id}: {str(e)}")
        raise e


def apply_extraction_rule(document, rule):
    """Apply a specific extraction rule to a document"""
    # This would implement the actual extraction logic
    # based on the rule type (xpath, css, regex, etc.)
    pass


@shared_task
def schedule_periodic_scraping():
    """Schedule periodic scraping for all active sources"""
    active_sources = ScrapingSource.objects.filter(is_active=True)
    
    for source in active_sources:
        # Check if source needs scraping (e.g., not scraped in last 24 hours)
        if should_scrape_source(source):
            start_scraping_job.delay(source.id)
            logger.info(f"Scheduled scraping for source {source.name}")


def should_scrape_source(source):
    """Determine if a source should be scraped based on its configuration"""
    if not source.last_scraped:
        return True
    
    # Check scraping frequency from config
    frequency_hours = source.scraping_config.get('frequency_hours', 24)
    time_since_last = timezone.now() - source.last_scraped
    
    return time_since_last.total_seconds() > (frequency_hours * 3600)
