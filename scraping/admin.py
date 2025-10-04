from django.contrib import admin
from .models import ScrapingSource, ScrapingJob, ScrapedDocument, ScrapingRule


@admin.register(ScrapingSource)
class ScrapingSourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'source_type', 'municipality', 'is_active', 'last_scraped']
    list_filter = ['source_type', 'is_active', 'municipality']
    search_fields = ['name', 'base_url']
    readonly_fields = ['created_at', 'updated_at', 'last_scraped']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'base_url', 'municipality', 'source_type', 'is_active')
        }),
        ('Configuration', {
            'fields': ('scraping_config',)
        }),
        ('Timestamps', {
            'fields': ('last_scraped', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ScrapingJob)
class ScrapingJobAdmin(admin.ModelAdmin):
    list_display = ['id', 'source', 'status', 'started_at', 'completed_at', 'items_saved']
    list_filter = ['status', 'source', 'started_at']
    search_fields = ['source__name', 'error_message']
    readonly_fields = ['created_at', 'started_at', 'completed_at']
    
    fieldsets = (
        ('Job Information', {
            'fields': ('source', 'status', 'job_config')
        }),
        ('Results', {
            'fields': ('items_found', 'items_processed', 'items_saved', 'error_message')
        }),
        ('Timestamps', {
            'fields': ('started_at', 'completed_at', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ScrapedDocument)
class ScrapedDocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'document_type', 'board_commission', 'meeting_date', 'is_processed']
    list_filter = ['document_type', 'is_processed', 'meeting_date', 'job__source']
    search_fields = ['title', 'board_commission', 'raw_content']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Document Information', {
            'fields': ('job', 'source_url', 'title', 'document_type', 'meeting_date', 'board_commission')
        }),
        ('File Information', {
            'fields': ('file_url', 'file_size', 'file_type')
        }),
        ('Content', {
            'fields': ('raw_content', 'extracted_data', 'is_processed'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(ScrapingRule)
class ScrapingRuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'source', 'rule_type', 'target_field', 'is_active', 'priority']
    list_filter = ['rule_type', 'is_active', 'source']
    search_fields = ['name', 'target_field', 'selector']
    ordering = ['-priority', 'name']
    
    fieldsets = (
        ('Rule Information', {
            'fields': ('name', 'source', 'rule_type', 'target_field', 'is_active', 'priority')
        }),
        ('Selector', {
            'fields': ('selector',),
            'description': 'The selector or pattern to match for data extraction'
        }),
    )