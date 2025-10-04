from rest_framework import serializers
from .models import ScrapingSource, ScrapingJob, ScrapedDocument, ScrapingRule


class ScrapingSourceSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source='municipality.name', read_only=True)
    
    class Meta:
        model = ScrapingSource
        fields = [
            'id', 'name', 'base_url', 'municipality', 'municipality_name',
            'source_type', 'is_active', 'last_scraped', 'scraping_config',
            'created_at', 'updated_at'
        ]


class ScrapingJobSerializer(serializers.ModelSerializer):
    source_name = serializers.CharField(source='source.name', read_only=True)
    duration = serializers.SerializerMethodField()
    
    class Meta:
        model = ScrapingJob
        fields = [
            'id', 'source', 'source_name', 'status', 'started_at', 'completed_at',
            'duration', 'items_found', 'items_processed', 'items_saved',
            'error_message', 'job_config', 'created_at'
        ]
    
    def get_duration(self, obj):
        if obj.started_at and obj.completed_at:
            delta = obj.completed_at - obj.started_at
            return delta.total_seconds()
        return None


class ScrapedDocumentSerializer(serializers.ModelSerializer):
    job_source = serializers.CharField(source='job.source.name', read_only=True)
    
    class Meta:
        model = ScrapedDocument
        fields = [
            'id', 'job', 'job_source', 'source_url', 'title', 'document_type',
            'meeting_date', 'board_commission', 'file_url', 'file_size',
            'file_type', 'raw_content', 'extracted_data', 'is_processed',
            'created_at'
        ]


class ScrapingRuleSerializer(serializers.ModelSerializer):
    source_name = serializers.CharField(source='source.name', read_only=True)
    
    class Meta:
        model = ScrapingRule
        fields = [
            'id', 'name', 'source', 'source_name', 'rule_type', 'selector',
            'target_field', 'is_active', 'priority', 'created_at'
        ]
