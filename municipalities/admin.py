from django.contrib import admin
from .models import County, Municipality, MunicipalityContact


@admin.register(County)
class CountyAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'population', 'area_sq_miles', 'created_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['name', 'code']
    ordering = ['name']


@admin.register(Municipality)
class MunicipalityAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'municipality_type', 'county', 'population', 
        'scraping_enabled', 'last_scraped', 'created_at'
    ]
    list_filter = [
        'municipality_type', 'county', 'scraping_enabled', 
        'created_at', 'updated_at'
    ]
    search_fields = ['name', 'county__name']
    ordering = ['county', 'name']
    raw_id_fields = ['county']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'municipality_type', 'county')
        }),
        ('Demographics', {
            'fields': ('population', 'area_sq_miles')
        }),
        ('Contact Information', {
            'fields': ('website_url', 'email', 'phone', 'address')
        }),
        ('Meeting Information', {
            'fields': ('meeting_schedule', 'agenda_url_pattern', 'minutes_url_pattern')
        }),
        ('Scraping Configuration', {
            'fields': ('scraping_config', 'scraping_enabled', 'last_scraped')
        }),
    )


@admin.register(MunicipalityContact)
class MunicipalityContactAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'title', 'municipality', 'contact_type', 
        'is_primary', 'email', 'phone'
    ]
    list_filter = ['contact_type', 'is_primary', 'municipality__county']
    search_fields = ['name', 'title', 'organization', 'municipality__name']
    ordering = ['municipality', 'is_primary', 'name']
    raw_id_fields = ['municipality']