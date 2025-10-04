from django.db import models
from django.contrib.auth.models import User
from municipalities.models import Municipality


class Meeting(models.Model):
    """Represents a public meeting (council, school board, etc.)"""
    MEETING_TYPES = [
        ('council', 'Council Meeting'),
        ('school_board', 'School Board Meeting'),
        ('planning_board', 'Planning Board Meeting'),
        ('zoning_board', 'Zoning Board Meeting'),
        ('budget', 'Budget Meeting'),
        ('special', 'Special Meeting'),
        ('workshop', 'Workshop'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('postponed', 'Postponed'),
    ]

    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name='meetings')
    meeting_type = models.CharField(max_length=20, choices=MEETING_TYPES)
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    
    # Meeting timing
    scheduled_date = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    
    # Location
    location = models.CharField(max_length=300, blank=True)
    is_virtual = models.BooleanField(default=False)
    virtual_link = models.URLField(max_length=500, blank=True)
    
    # Document URLs
    agenda_url = models.URLField(max_length=500, blank=True)
    minutes_url = models.URLField(max_length=500, blank=True)
    video_url = models.URLField(max_length=500, blank=True)
    
    # Processing status
    agenda_processed = models.BooleanField(default=False)
    minutes_processed = models.BooleanField(default=False)
    last_processed = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-scheduled_date']
        indexes = [
            models.Index(fields=['municipality', 'scheduled_date']),
            models.Index(fields=['meeting_type', 'scheduled_date']),
            models.Index(fields=['status', 'scheduled_date']),
        ]

    def __str__(self):
        return f"{self.municipality.name} - {self.get_meeting_type_display()} - {self.scheduled_date.strftime('%Y-%m-%d')}"

    @property
    def is_upcoming(self):
        from django.utils import timezone
        return self.scheduled_date > timezone.now()

    @property
    def is_past(self):
        from django.utils import timezone
        return self.scheduled_date < timezone.now()


class Document(models.Model):
    """Represents a document (agenda, minutes, etc.) from a meeting"""
    DOCUMENT_TYPES = [
        ('agenda', 'Agenda'),
        ('minutes', 'Minutes'),
        ('budget', 'Budget Document'),
        ('resolution', 'Resolution'),
        ('ordinance', 'Ordinance'),
        ('contract', 'Contract'),
        ('other', 'Other'),
    ]

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    title = models.CharField(max_length=300)
    description = models.TextField(blank=True)
    
    # File information
    file_url = models.URLField(max_length=500)
    file_size = models.PositiveIntegerField(null=True, blank=True)
    file_type = models.CharField(max_length=50, blank=True)  # PDF, DOC, etc.
    
    # Content
    raw_content = models.TextField(blank=True)  # Extracted text content
    processed_content = models.JSONField(default=dict, blank=True)  # Structured data
    
    # Processing status
    is_processed = models.BooleanField(default=False)
    processing_error = models.TextField(blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['meeting', 'document_type']),
            models.Index(fields=['is_processed', 'created_at']),
        ]

    def __str__(self):
        return f"{self.meeting} - {self.get_document_type_display()} - {self.title}"


class AgendaItem(models.Model):
    """Individual items from meeting agendas"""
    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name='agenda_items')
    item_number = models.CharField(max_length=20, blank=True)
    title = models.CharField(max_length=500)
    description = models.TextField(blank=True)
    
    # Timing
    estimated_duration = models.PositiveIntegerField(null=True, blank=True)  # minutes
    actual_duration = models.PositiveIntegerField(null=True, blank=True)  # minutes
    
    # Status
    status = models.CharField(max_length=50, default='pending')  # pending, in_progress, completed, deferred
    
    # Related documents
    supporting_documents = models.JSONField(default=list, blank=True)
    
    # Processing
    is_processed = models.BooleanField(default=False)
    extracted_data = models.JSONField(default=dict, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['meeting', 'item_number', 'id']

    def __str__(self):
        return f"{self.meeting} - Item {self.item_number}: {self.title}"


class MeetingAttendee(models.Model):
    """People who attended or were supposed to attend a meeting"""
    ATTENDEE_TYPES = [
        ('official', 'Municipal Official'),
        ('staff', 'Staff Member'),
        ('public', 'Public Attendee'),
        ('vendor', 'Vendor/Contractor'),
        ('other', 'Other'),
    ]

    meeting = models.ForeignKey(Meeting, on_delete=models.CASCADE, related_name='attendees')
    name = models.CharField(max_length=200)
    title = models.CharField(max_length=200, blank=True)
    organization = models.CharField(max_length=200, blank=True)
    attendee_type = models.CharField(max_length=20, choices=ATTENDEE_TYPES)
    was_present = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['meeting', 'attendee_type', 'name']

    def __str__(self):
        return f"{self.name} - {self.meeting}"