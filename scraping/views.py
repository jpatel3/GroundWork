from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import ScrapingSource, ScrapingJob, ScrapedDocument, ScrapingRule
from .serializers import (
    ScrapingSourceSerializer, ScrapingJobSerializer,
    ScrapedDocumentSerializer, ScrapingRuleSerializer
)
from .tasks import start_scraping_job


class ScrapingSourceViewSet(viewsets.ModelViewSet):
    queryset = ScrapingSource.objects.all()
    serializer_class = ScrapingSourceSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['source_type', 'is_active', 'municipality']
    search_fields = ['name', 'base_url']
    ordering_fields = ['name', 'last_scraped', 'created_at']
    ordering = ['name']

    @action(detail=True, methods=['post'])
    def start_scraping(self, request, pk=None):
        """Start a scraping job for this source"""
        source = self.get_object()
        if not source.is_active:
            return Response(
                {'error': 'Source is not active'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Start the scraping job asynchronously
        job = start_scraping_job.delay(source.id, request.data.get('config', {}))
        
        return Response({
            'message': 'Scraping job started',
            'job_id': job.id
        })

    @action(detail=True, methods=['get'])
    def recent_jobs(self, request, pk=None):
        """Get recent scraping jobs for this source"""
        source = self.get_object()
        jobs = source.scrapingjob_set.all()[:10]
        serializer = ScrapingJobSerializer(jobs, many=True)
        return Response(serializer.data)


class ScrapingJobViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ScrapingJob.objects.all()
    serializer_class = ScrapingJobSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'source']
    ordering_fields = ['created_at', 'started_at', 'completed_at']
    ordering = ['-created_at']

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a running scraping job"""
        job = self.get_object()
        if job.status == 'running':
            job.status = 'cancelled'
            job.save()
            return Response({'message': 'Job cancelled'})
        return Response(
            {'error': 'Job cannot be cancelled'}, 
            status=status.HTTP_400_BAD_REQUEST
        )


class ScrapedDocumentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ScrapedDocument.objects.all()
    serializer_class = ScrapedDocumentSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['document_type', 'is_processed', 'job']
    search_fields = ['title', 'board_commission', 'raw_content']
    ordering_fields = ['meeting_date', 'created_at']
    ordering = ['-meeting_date', '-created_at']

    @action(detail=True, methods=['post'])
    def reprocess(self, request, pk=None):
        """Reprocess a document with updated extraction rules"""
        document = self.get_object()
        # This would trigger reprocessing with current rules
        return Response({'message': 'Document queued for reprocessing'})


class ScrapingRuleViewSet(viewsets.ModelViewSet):
    queryset = ScrapingRule.objects.all()
    serializer_class = ScrapingRuleSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['source', 'rule_type', 'is_active']
    search_fields = ['name', 'target_field']
    ordering_fields = ['priority', 'name', 'created_at']
    ordering = ['-priority', 'name']