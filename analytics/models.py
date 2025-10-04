from django.db import models
from django.contrib.auth.models import User
from municipalities.models import Municipality
from opportunities.models import Opportunity, Company


class EconomicActivityIndex(models.Model):
    """Economic activity index for municipalities over time"""
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name='activity_indexes')
    date = models.DateField()
    
    # Index scores (0-100)
    overall_score = models.FloatField()
    infrastructure_score = models.FloatField()
    development_score = models.FloatField()
    education_score = models.FloatField()
    technology_score = models.FloatField()
    
    # Activity metrics
    total_opportunities = models.PositiveIntegerField(default=0)
    total_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    new_projects = models.PositiveIntegerField(default=0)
    contract_awards = models.PositiveIntegerField(default=0)
    
    # Trend indicators
    month_over_month_change = models.FloatField(null=True, blank=True)
    year_over_year_change = models.FloatField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['municipality', 'date']
        ordering = ['-date', 'municipality']
        indexes = [
            models.Index(fields=['municipality', 'date']),
            models.Index(fields=['overall_score', 'date']),
        ]

    def __str__(self):
        return f"{self.municipality.name} - {self.date} (Score: {self.overall_score})"


class SectorAnalysis(models.Model):
    """Analysis of economic activity by sector"""
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name='sector_analyses')
    sector = models.CharField(max_length=100)
    date = models.DateField()
    
    # Activity metrics
    opportunity_count = models.PositiveIntegerField(default=0)
    total_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    average_amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    
    # Growth metrics
    growth_rate = models.FloatField(null=True, blank=True)
    market_share = models.FloatField(null=True, blank=True)  # % of total municipal activity
    
    # Company activity
    active_companies = models.PositiveIntegerField(default=0)
    new_companies = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['municipality', 'sector', 'date']
        ordering = ['-date', 'municipality', 'sector']
        indexes = [
            models.Index(fields=['municipality', 'sector', 'date']),
            models.Index(fields=['sector', 'total_amount']),
        ]

    def __str__(self):
        return f"{self.municipality.name} - {self.sector} - {self.date}"


class CompanyAnalysis(models.Model):
    """Analysis of company activity in municipal contracts"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='analyses')
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name='company_analyses')
    date = models.DateField()
    
    # Contract metrics
    total_contracts = models.PositiveIntegerField(default=0)
    total_value = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    average_contract_value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    
    # Success metrics
    win_rate = models.FloatField(null=True, blank=True)  # % of bids won
    market_share = models.FloatField(null=True, blank=True)  # % of total municipal spending
    
    # Activity trends
    is_active = models.BooleanField(default=True)
    months_since_last_contract = models.PositiveIntegerField(null=True, blank=True)
    growth_rate = models.FloatField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'municipality', 'date']
        ordering = ['-date', 'company']
        indexes = [
            models.Index(fields=['company', 'municipality', 'date']),
            models.Index(fields=['total_value', 'date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.municipality.name} - {self.date}"


class TrendAnalysis(models.Model):
    """Analysis of trends across municipalities and sectors"""
    TREND_TYPES = [
        ('municipality', 'Municipality'),
        ('sector', 'Sector'),
        ('company', 'Company'),
        ('project_type', 'Project Type'),
        ('amount', 'Amount'),
    ]

    trend_type = models.CharField(max_length=20, choices=TREND_TYPES)
    identifier = models.CharField(max_length=200)  # municipality name, sector, etc.
    date = models.DateField()
    
    # Trend metrics
    current_value = models.FloatField()
    previous_value = models.FloatField(null=True, blank=True)
    change_percentage = models.FloatField(null=True, blank=True)
    change_direction = models.CharField(max_length=10, blank=True)  # up, down, stable
    
    # Confidence and significance
    confidence_score = models.FloatField(default=0.5)  # 0-1
    significance_score = models.FloatField(default=0.5)  # 0-1
    is_significant = models.BooleanField(default=False)
    
    # Additional data
    metadata = models.JSONField(default=dict, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['trend_type', 'identifier', 'date']
        ordering = ['-date', 'trend_type', 'identifier']
        indexes = [
            models.Index(fields=['trend_type', 'date']),
            models.Index(fields=['is_significant', 'date']),
        ]

    def __str__(self):
        return f"{self.get_trend_type_display()} - {self.identifier} - {self.date}"


class UserDashboard(models.Model):
    """User dashboard configurations and preferences"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='dashboard')
    
    # Dashboard layout
    layout_config = models.JSONField(default=dict, blank=True)
    widget_config = models.JSONField(default=dict, blank=True)
    
    # Default filters
    default_municipalities = models.ManyToManyField(Municipality, blank=True)
    default_opportunity_types = models.JSONField(default=list, blank=True)
    default_time_range = models.CharField(max_length=20, default='30_days')
    
    # Display preferences
    items_per_page = models.PositiveIntegerField(default=20)
    sort_preference = models.CharField(max_length=50, default='-created_at')
    
    # Notification preferences
    email_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=False)
    notification_frequency = models.CharField(max_length=20, default='daily')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Dashboard - {self.user.username}"


class Report(models.Model):
    """Generated reports and analytics"""
    REPORT_TYPES = [
        ('municipality_summary', 'Municipality Summary'),
        ('sector_analysis', 'Sector Analysis'),
        ('company_profile', 'Company Profile'),
        ('trend_report', 'Trend Report'),
        ('custom', 'Custom Report'),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    report_type = models.CharField(max_length=30, choices=REPORT_TYPES)
    
    # Report configuration
    parameters = models.JSONField(default=dict, blank=True)
    filters = models.JSONField(default=dict, blank=True)
    
    # Generated content
    content = models.JSONField(default=dict, blank=True)
    summary = models.TextField(blank=True)
    
    # File attachments
    pdf_file = models.FileField(upload_to='reports/', blank=True)
    excel_file = models.FileField(upload_to='reports/', blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_public = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['report_type', 'created_at']),
            models.Index(fields=['created_by', 'created_at']),
        ]

    def __str__(self):
        return f"{self.name} - {self.get_report_type_display()}"