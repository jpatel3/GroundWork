from django.db import models
from django.contrib.auth.models import User
from municipalities.models import Municipality
from meetings.models import Meeting, Document


class Company(models.Model):
    """Companies mentioned in municipal documents"""
    name = models.CharField(max_length=300)
    legal_name = models.CharField(max_length=300, blank=True)
    industry = models.CharField(max_length=100, blank=True)
    sector = models.CharField(max_length=100, blank=True)
    
    # Contact information
    website = models.URLField(max_length=500, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    
    # Financial information
    stock_ticker = models.CharField(max_length=20, blank=True)
    market_cap = models.BigIntegerField(null=True, blank=True)
    revenue = models.BigIntegerField(null=True, blank=True)
    
    # Classification
    is_public = models.BooleanField(default=False)
    is_contractor = models.BooleanField(default=False)
    is_vendor = models.BooleanField(default=False)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['industry', 'sector']),
            models.Index(fields=['is_public', 'is_contractor']),
        ]

    def __str__(self):
        return self.name


class Project(models.Model):
    """Infrastructure and development projects"""
    PROJECT_TYPES = [
        ('infrastructure', 'Infrastructure'),
        ('development', 'Development'),
        ('education', 'Education'),
        ('transportation', 'Transportation'),
        ('utilities', 'Utilities'),
        ('public_facilities', 'Public Facilities'),
        ('environmental', 'Environmental'),
        ('technology', 'Technology'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('proposed', 'Proposed'),
        ('approved', 'Approved'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('on_hold', 'On Hold'),
    ]

    name = models.CharField(max_length=500)
    description = models.TextField(blank=True)
    project_type = models.CharField(max_length=30, choices=PROJECT_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='proposed')
    
    # Location
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name='projects')
    address = models.TextField(blank=True)
    coordinates = models.JSONField(default=dict, blank=True)  # lat/lng if available
    
    # Financial information
    estimated_cost = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    actual_cost = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    funding_source = models.CharField(max_length=200, blank=True)
    
    # Timeline
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    estimated_duration_days = models.PositiveIntegerField(null=True, blank=True)
    
    # Related entities
    primary_contractor = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name='primary_projects')
    related_companies = models.ManyToManyField(Company, blank=True, related_name='related_projects')
    
    # Source information
    source_meeting = models.ForeignKey(Meeting, on_delete=models.SET_NULL, null=True, blank=True)
    source_document = models.ForeignKey(Document, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['municipality', 'project_type']),
            models.Index(fields=['status', 'start_date']),
            models.Index(fields=['estimated_cost', 'created_at']),
        ]

    def __str__(self):
        return f"{self.name} - {self.municipality.name}"


class Opportunity(models.Model):
    """Economic opportunities extracted from municipal data"""
    OPPORTUNITY_TYPES = [
        ('contract_award', 'Contract Award'),
        ('budget_allocation', 'Budget Allocation'),
        ('land_use_change', 'Land Use Change'),
        ('infrastructure_project', 'Infrastructure Project'),
        ('edtech_purchase', 'EdTech Purchase'),
        ('tax_incentive', 'Tax Incentive'),
        ('permit_approval', 'Permit Approval'),
        ('redevelopment', 'Redevelopment'),
        ('other', 'Other'),
    ]

    PRIORITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]

    CONFIDENCE_LEVELS = [
        ('low', 'Low (0-40%)'),
        ('medium', 'Medium (40-70%)'),
        ('high', 'High (70-90%)'),
        ('very_high', 'Very High (90%+)'),
    ]

    # Basic information
    title = models.CharField(max_length=500)
    description = models.TextField()
    opportunity_type = models.CharField(max_length=30, choices=OPPORTUNITY_TYPES)
    
    # Financial details
    amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default='USD')
    
    # Location and scope
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name='opportunities')
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True, related_name='opportunities')
    
    # Timeline
    announcement_date = models.DateField()
    deadline_date = models.DateField(null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    # Classification
    priority = models.CharField(max_length=20, choices=PRIORITY_LEVELS, default='medium')
    confidence_score = models.IntegerField(default=50)  # 0-100
    confidence_level = models.CharField(max_length=20, choices=CONFIDENCE_LEVELS, default='medium')
    
    # Related entities
    companies = models.ManyToManyField(Company, blank=True, related_name='opportunities')
    primary_company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name='primary_opportunities')
    
    # Source information
    source_meeting = models.ForeignKey(Meeting, on_delete=models.SET_NULL, null=True, blank=True)
    source_document = models.ForeignKey(Document, on_delete=models.SET_NULL, null=True, blank=True)
    source_text = models.TextField(blank=True)  # Original text that led to this opportunity
    
    # Processing
    is_verified = models.BooleanField(default=False)
    verification_notes = models.TextField(blank=True)
    extracted_data = models.JSONField(default=dict, blank=True)
    
    # User interaction
    is_favorite = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    tags = models.JSONField(default=list, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-announcement_date', '-created_at']
        indexes = [
            models.Index(fields=['municipality', 'opportunity_type']),
            models.Index(fields=['amount', 'announcement_date']),
            models.Index(fields=['priority', 'confidence_score']),
            models.Index(fields=['is_verified', 'created_at']),
        ]

    def __str__(self):
        return f"{self.title} - {self.municipality.name}"

    def save(self, *args, **kwargs):
        # Auto-set confidence level based on score
        if self.confidence_score >= 90:
            self.confidence_level = 'very_high'
        elif self.confidence_score >= 70:
            self.confidence_level = 'high'
        elif self.confidence_score >= 40:
            self.confidence_level = 'medium'
        else:
            self.confidence_level = 'low'
        super().save(*args, **kwargs)


class Alert(models.Model):
    """User-defined alerts for opportunities"""
    ALERT_TYPES = [
        ('new_opportunity', 'New Opportunity'),
        ('amount_threshold', 'Amount Threshold'),
        ('municipality', 'Municipality'),
        ('company', 'Company'),
        ('project_type', 'Project Type'),
        ('custom', 'Custom'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alerts')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    
    # Filter criteria
    municipalities = models.ManyToManyField(Municipality, blank=True)
    opportunity_types = models.JSONField(default=list, blank=True)
    min_amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    max_amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    companies = models.ManyToManyField(Company, blank=True)
    keywords = models.JSONField(default=list, blank=True)
    
    # Settings
    is_active = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=True)
    frequency = models.CharField(max_length=20, default='immediate')  # immediate, daily, weekly
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_triggered = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.user.username}"


class OpportunityView(models.Model):
    """Track user views of opportunities"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='opportunity_views')
    opportunity = models.ForeignKey(Opportunity, on_delete=models.CASCADE, related_name='views')
    viewed_at = models.DateTimeField(auto_now_add=True)
    time_spent_seconds = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        unique_together = ['user', 'opportunity', 'viewed_at']
        ordering = ['-viewed_at']

    def __str__(self):
        return f"{self.user.username} viewed {self.opportunity.title}"