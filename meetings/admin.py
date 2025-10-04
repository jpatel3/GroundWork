from django.contrib import admin
from .models import Meeting, Document, AgendaItem, MeetingAttendee


@admin.register(Meeting)
class MeetingAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'municipality', 'meeting_type', 'scheduled_date', 
        'status', 'is_virtual', 'created_at'
    ]
    list_filter = [
        'meeting_type', 'status', 'is_virtual', 'municipality__county',
        'scheduled_date', 'created_at'
    ]
    search_fields = ['title', 'description', 'municipality__name']
    ordering = ['-scheduled_date']
    raw_id_fields = ['municipality', 'created_by']
    date_hierarchy = 'scheduled_date'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('municipality', 'meeting_type', 'title', 'description')
        }),
        ('Timing', {
            'fields': ('scheduled_date', 'duration_minutes', 'status')
        }),
        ('Location', {
            'fields': ('location', 'is_virtual', 'virtual_link')
        }),
        ('Documents', {
            'fields': ('agenda_url', 'minutes_url', 'video_url')
        }),
        ('Processing Status', {
            'fields': ('agenda_processed', 'minutes_processed', 'last_processed')
        }),
    )


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'meeting', 'document_type', 'file_type', 
        'is_processed', 'created_at'
    ]
    list_filter = [
        'document_type', 'file_type', 'is_processed', 
        'meeting__municipality__county', 'created_at'
    ]
    search_fields = ['title', 'description', 'meeting__title', 'meeting__municipality__name']
    ordering = ['-created_at']
    raw_id_fields = ['meeting']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('meeting', 'document_type', 'title', 'description')
        }),
        ('File Information', {
            'fields': ('file_url', 'file_size', 'file_type')
        }),
        ('Content', {
            'fields': ('raw_content', 'processed_content')
        }),
        ('Processing Status', {
            'fields': ('is_processed', 'processing_error', 'processed_at')
        }),
    )


@admin.register(AgendaItem)
class AgendaItemAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'meeting', 'item_number', 'status', 
        'estimated_duration', 'is_processed'
    ]
    list_filter = [
        'status', 'is_processed', 'meeting__municipality__county',
        'meeting__meeting_type', 'created_at'
    ]
    search_fields = ['title', 'description', 'meeting__title', 'meeting__municipality__name']
    ordering = ['meeting', 'item_number']
    raw_id_fields = ['meeting']


@admin.register(MeetingAttendee)
class MeetingAttendeeAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'title', 'meeting', 'attendee_type', 
        'was_present', 'organization'
    ]
    list_filter = [
        'attendee_type', 'was_present', 'meeting__municipality__county',
        'meeting__meeting_type', 'created_at'
    ]
    search_fields = ['name', 'title', 'organization', 'meeting__title', 'meeting__municipality__name']
    ordering = ['meeting', 'attendee_type', 'name']
    raw_id_fields = ['meeting']