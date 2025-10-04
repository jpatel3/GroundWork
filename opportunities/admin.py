from django.contrib import admin
from .models import Company, Project, Opportunity, Alert, OpportunityView


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'industry', 'sector', 'is_public', 'stock_ticker',
        'is_contractor', 'is_vendor', 'created_at'
    ]
    list_filter = [
        'industry', 'sector', 'is_public', 'is_contractor', 
        'is_vendor', 'created_at'
    ]
    search_fields = ['name', 'legal_name', 'industry', 'sector']
    ordering = ['name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'legal_name', 'industry', 'sector')
        }),
        ('Contact Information', {
            'fields': ('website', 'email', 'phone', 'address')
        }),
        ('Financial Information', {
            'fields': ('stock_ticker', 'market_cap', 'revenue')
        }),
        ('Classification', {
            'fields': ('is_public', 'is_contractor', 'is_vendor')
        }),
    )


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'municipality', 'project_type', 'status', 
        'estimated_cost', 'start_date', 'created_at'
    ]
    list_filter = [
        'project_type', 'status', 'municipality__county',
        'start_date', 'created_at'
    ]
    search_fields = ['name', 'description', 'municipality__name']
    ordering = ['-created_at']
    raw_id_fields = ['municipality', 'primary_contractor', 'source_meeting', 'source_document', 'created_by']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'project_type', 'status')
        }),
        ('Location', {
            'fields': ('municipality', 'address', 'coordinates')
        }),
        ('Financial Information', {
            'fields': ('estimated_cost', 'actual_cost', 'funding_source')
        }),
        ('Timeline', {
            'fields': ('start_date', 'end_date', 'estimated_duration_days')
        }),
        ('Related Entities', {
            'fields': ('primary_contractor', 'related_companies')
        }),
        ('Source Information', {
            'fields': ('source_meeting', 'source_document')
        }),
    )


@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'municipality', 'opportunity_type', 'amount', 
        'announcement_date', 'priority', 'confidence_score', 
        'is_verified', 'created_at'
    ]
    list_filter = [
        'opportunity_type', 'priority', 'confidence_level', 
        'is_verified', 'municipality__county', 'announcement_date', 'created_at'
    ]
    search_fields = [
        'title', 'description', 'municipality__name', 
        'primary_company__name', 'source_text'
    ]
    ordering = ['-announcement_date']
    raw_id_fields = [
        'municipality', 'project', 'primary_company', 
        'source_meeting', 'source_document', 'created_by'
    ]
    date_hierarchy = 'announcement_date'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'opportunity_type')
        }),
        ('Financial Details', {
            'fields': ('amount', 'currency')
        }),
        ('Location and Scope', {
            'fields': ('municipality', 'project')
        }),
        ('Timeline', {
            'fields': ('announcement_date', 'deadline_date', 'start_date', 'end_date')
        }),
        ('Classification', {
            'fields': ('priority', 'confidence_score', 'confidence_level')
        }),
        ('Related Entities', {
            'fields': ('companies', 'primary_company')
        }),
        ('Source Information', {
            'fields': ('source_meeting', 'source_document', 'source_text')
        }),
        ('Processing', {
            'fields': ('is_verified', 'verification_notes', 'extracted_data')
        }),
        ('User Interaction', {
            'fields': ('is_favorite', 'notes', 'tags')
        }),
    )


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'user', 'alert_type', 'is_active', 
        'email_enabled', 'frequency', 'last_triggered', 'created_at'
    ]
    list_filter = [
        'alert_type', 'is_active', 'email_enabled', 
        'frequency', 'created_at'
    ]
    search_fields = ['name', 'description', 'user__username']
    ordering = ['-created_at']
    raw_id_fields = ['user']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'name', 'description', 'alert_type')
        }),
        ('Filter Criteria', {
            'fields': ('municipalities', 'opportunity_types', 'min_amount', 'max_amount', 'companies', 'keywords')
        }),
        ('Settings', {
            'fields': ('is_active', 'email_enabled', 'frequency')
        }),
    )


@admin.register(OpportunityView)
class OpportunityViewAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'opportunity', 'viewed_at', 'time_spent_seconds'
    ]
    list_filter = [
        'viewed_at', 'opportunity__municipality__county',
        'opportunity__opportunity_type'
    ]
    search_fields = [
        'user__username', 'opportunity__title', 
        'opportunity__municipality__name'
    ]
    ordering = ['-viewed_at']
    raw_id_fields = ['user', 'opportunity']
    date_hierarchy = 'viewed_at'