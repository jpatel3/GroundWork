from django.contrib import admin
from .models import (
    EconomicActivityIndex, SectorAnalysis, CompanyAnalysis,
    TrendAnalysis, UserDashboard, Report
)


@admin.register(EconomicActivityIndex)
class EconomicActivityIndexAdmin(admin.ModelAdmin):
    list_display = [
        'municipality', 'date', 'overall_score', 'infrastructure_score',
        'development_score', 'education_score', 'total_opportunities', 'total_amount'
    ]
    list_filter = [
        'municipality__county', 'date', 'created_at'
    ]
    search_fields = ['municipality__name']
    ordering = ['-date', 'municipality']
    raw_id_fields = ['municipality']
    date_hierarchy = 'date'


@admin.register(SectorAnalysis)
class SectorAnalysisAdmin(admin.ModelAdmin):
    list_display = [
        'municipality', 'sector', 'date', 'opportunity_count',
        'total_amount', 'growth_rate', 'market_share'
    ]
    list_filter = [
        'sector', 'municipality__county', 'date', 'created_at'
    ]
    search_fields = ['municipality__name', 'sector']
    ordering = ['-date', 'municipality', 'sector']
    raw_id_fields = ['municipality']
    date_hierarchy = 'date'


@admin.register(CompanyAnalysis)
class CompanyAnalysisAdmin(admin.ModelAdmin):
    list_display = [
        'company', 'municipality', 'date', 'total_contracts',
        'total_value', 'win_rate', 'market_share', 'is_active'
    ]
    list_filter = [
        'company__industry', 'municipality__county', 'is_active', 'date', 'created_at'
    ]
    search_fields = ['company__name', 'municipality__name']
    ordering = ['-date', 'company']
    raw_id_fields = ['company', 'municipality']
    date_hierarchy = 'date'


@admin.register(TrendAnalysis)
class TrendAnalysisAdmin(admin.ModelAdmin):
    list_display = [
        'trend_type', 'identifier', 'date', 'current_value',
        'change_percentage', 'change_direction', 'is_significant',
        'confidence_score'
    ]
    list_filter = [
        'trend_type', 'is_significant', 'change_direction', 'date', 'created_at'
    ]
    search_fields = ['identifier', 'trend_type']
    ordering = ['-date', 'trend_type', 'identifier']
    date_hierarchy = 'date'


@admin.register(UserDashboard)
class UserDashboardAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'email_notifications', 'push_notifications',
        'notification_frequency', 'created_at'
    ]
    list_filter = [
        'email_notifications', 'push_notifications', 
        'notification_frequency', 'created_at'
    ]
    search_fields = ['user__username', 'user__email']
    ordering = ['-created_at']
    raw_id_fields = ['user']
    
    fieldsets = (
        ('User', {
            'fields': ('user',)
        }),
        ('Layout Configuration', {
            'fields': ('layout_config', 'widget_config')
        }),
        ('Default Filters', {
            'fields': ('default_municipalities', 'default_opportunity_types', 'default_time_range')
        }),
        ('Display Preferences', {
            'fields': ('items_per_page', 'sort_preference')
        }),
        ('Notification Preferences', {
            'fields': ('email_notifications', 'push_notifications', 'notification_frequency')
        }),
    )


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'report_type', 'created_by', 'is_public',
        'created_at', 'has_pdf', 'has_excel'
    ]
    list_filter = [
        'report_type', 'is_public', 'created_at'
    ]
    search_fields = ['name', 'description', 'created_by__username']
    ordering = ['-created_at']
    raw_id_fields = ['created_by']
    
    def has_pdf(self, obj):
        return bool(obj.pdf_file)
    has_pdf.boolean = True
    has_pdf.short_description = 'Has PDF'
    
    def has_excel(self, obj):
        return bool(obj.excel_file)
    has_excel.boolean = True
    has_excel.short_description = 'Has Excel'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'report_type', 'created_by', 'is_public')
        }),
        ('Report Configuration', {
            'fields': ('parameters', 'filters')
        }),
        ('Generated Content', {
            'fields': ('content', 'summary')
        }),
        ('File Attachments', {
            'fields': ('pdf_file', 'excel_file')
        }),
    )