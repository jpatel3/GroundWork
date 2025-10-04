from celery import shared_task
from django.utils import timezone
from .models import Opportunity, Company, Project
import logging

logger = logging.getLogger(__name__)


@shared_task
def process_meeting_document(document_id):
    """
    Process a meeting document to extract opportunities
    """
    from meetings.models import Document
    
    try:
        document = Document.objects.get(id=document_id)
        logger.info(f"Processing document: {document.title}")
        
        # This is a placeholder for the actual LLM processing
        # In a real implementation, you would:
        # 1. Extract text from the document
        # 2. Use OpenAI API to identify opportunities
        # 3. Create Opportunity objects
        # 4. Link to companies and projects
        
        # For now, we'll just mark it as processed
        document.is_processed = True
        document.processed_at = timezone.now()
        document.save()
        
        logger.info(f"Successfully processed document: {document.title}")
        return f"Processed document {document_id}"
        
    except Document.DoesNotExist:
        logger.error(f"Document {document_id} not found")
        return f"Document {document_id} not found"
    except Exception as e:
        logger.error(f"Error processing document {document_id}: {str(e)}")
        return f"Error processing document {document_id}: {str(e)}"


@shared_task
def update_economic_activity_index(municipality_id):
    """
    Update the economic activity index for a municipality
    """
    from analytics.models import EconomicActivityIndex
    from municipalities.models import Municipality
    
    try:
        municipality = Municipality.objects.get(id=municipality_id)
        
        # Calculate activity metrics
        recent_opportunities = Opportunity.objects.filter(
            municipality=municipality,
            announcement_date__gte=timezone.now().date() - timezone.timedelta(days=30)
        )
        
        total_opportunities = recent_opportunities.count()
        total_amount = sum(opp.amount or 0 for opp in recent_opportunities)
        
        # Calculate scores (simplified)
        overall_score = min(100, (total_opportunities * 10) + (total_amount / 100000))
        
        # Create or update activity index
        activity_index, created = EconomicActivityIndex.objects.get_or_create(
            municipality=municipality,
            date=timezone.now().date(),
            defaults={
                'overall_score': overall_score,
                'infrastructure_score': overall_score * 0.8,
                'development_score': overall_score * 0.9,
                'education_score': overall_score * 0.7,
                'technology_score': overall_score * 0.6,
                'total_opportunities': total_opportunities,
                'total_amount': total_amount,
                'new_projects': 0,
                'contract_awards': 0,
            }
        )
        
        if not created:
            activity_index.overall_score = overall_score
            activity_index.total_opportunities = total_opportunities
            activity_index.total_amount = total_amount
            activity_index.save()
        
        logger.info(f"Updated activity index for {municipality.name}")
        return f"Updated activity index for {municipality.name}"
        
    except Municipality.DoesNotExist:
        logger.error(f"Municipality {municipality_id} not found")
        return f"Municipality {municipality_id} not found"
    except Exception as e:
        logger.error(f"Error updating activity index for municipality {municipality_id}: {str(e)}")
        return f"Error updating activity index: {str(e)}"


@shared_task
def scrape_municipality_meetings(municipality_id):
    """
    Scrape meetings for a specific municipality
    """
    from municipalities.models import Municipality
    from meetings.models import Meeting
    
    try:
        municipality = Municipality.objects.get(id=municipality_id)
        logger.info(f"Starting scraping for {municipality.name}")
        
        # This is a placeholder for the actual scraping logic
        # In a real implementation, you would:
        # 1. Check the municipality's scraping configuration
        # 2. Scrape the meeting schedule
        # 3. Download agendas and minutes
        # 4. Create Meeting and Document objects
        # 5. Queue documents for processing
        
        # For now, we'll just update the last_scraped timestamp
        municipality.last_scraped = timezone.now()
        municipality.save()
        
        logger.info(f"Completed scraping for {municipality.name}")
        return f"Scraped meetings for {municipality.name}"
        
    except Municipality.DoesNotExist:
        logger.error(f"Municipality {municipality_id} not found")
        return f"Municipality {municipality_id} not found"
    except Exception as e:
        logger.error(f"Error scraping municipality {municipality_id}: {str(e)}")
        return f"Error scraping municipality: {str(e)}"
