from django.db import models
from municipalities.models import Municipality


class ScrapingSource(models.Model):
    """Represents a source website for scraping municipal data"""
    name = models.CharField(max_length=200)
    base_url = models.URLField()
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, null=True, blank=True)
    source_type = models.CharField(
        max_length=50,
        choices=[
            ('agenda_center', 'Agenda Center'),
            ('meeting_calendar', 'Meeting Calendar'),
            ('budget_documents', 'Budget Documents'),
            ('contract_awards', 'Contract Awards'),
            ('rss_feed', 'RSS Feed'),
        ]
    )
    scraper_class = models.CharField(
        max_length=100,
        default='GenericScraper',
        help_text="Python class name for the scraper (e.g., 'HunterdonAgendaScraper')"
    )
    is_active = models.BooleanField(default=True)
    last_scraped = models.DateTimeField(null=True, blank=True)
    scraping_config = models.JSONField(default=dict, help_text="Configuration for scraping this source")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.source_type})"


class ScrapingJob(models.Model):
    """Tracks individual scraping jobs"""
    source = models.ForeignKey(ScrapingSource, on_delete=models.CASCADE)
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('running', 'Running'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
            ('cancelled', 'Cancelled'),
        ],
        default='pending'
    )
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    items_found = models.IntegerField(default=0)
    items_processed = models.IntegerField(default=0)
    items_saved = models.IntegerField(default=0)
    error_message = models.TextField(blank=True)
    job_config = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Job {self.id} - {self.source.name} ({self.status})"


class ScrapedDocument(models.Model):
    """Stores scraped documents and their metadata"""
    job = models.ForeignKey(ScrapingJob, on_delete=models.CASCADE, related_name='documents')
    source_url = models.URLField()
    title = models.CharField(max_length=500)
    document_type = models.CharField(
        max_length=50,
        choices=[
            ('agenda', 'Agenda'),
            ('minutes', 'Minutes'),
            ('budget', 'Budget Document'),
            ('contract', 'Contract Award'),
            ('resolution', 'Resolution'),
            ('other', 'Other'),
        ]
    )
    meeting_date = models.DateField(null=True, blank=True)
    board_commission = models.CharField(max_length=200, blank=True)
    file_url = models.URLField(blank=True)
    file_size = models.IntegerField(null=True, blank=True)
    file_type = models.CharField(max_length=10, blank=True)  # PDF, DOC, etc.
    raw_content = models.TextField(blank=True)
    extracted_data = models.JSONField(default=dict)
    is_processed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-meeting_date', '-created_at']

    def __str__(self):
        return f"{self.title} - {self.document_type}"


class ScrapingRule(models.Model):
    """Defines rules for extracting specific data from scraped content"""
    name = models.CharField(max_length=200)
    source = models.ForeignKey(ScrapingSource, on_delete=models.CASCADE)
    rule_type = models.CharField(
        max_length=50,
        choices=[
            ('xpath', 'XPath Selector'),
            ('css', 'CSS Selector'),
            ('regex', 'Regular Expression'),
            ('json_path', 'JSON Path'),
        ]
    )
    selector = models.TextField(help_text="The selector or pattern to match")
    target_field = models.CharField(max_length=100, help_text="Field to populate with extracted data")
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(default=0, help_text="Higher numbers = higher priority")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-priority', 'name']

    def __str__(self):
        return f"{self.name} ({self.rule_type})"


class WebsiteStructure(models.Model):
    """Defines the structure of a municipal website for scraping"""
    name = models.CharField(max_length=200, help_text="Name of the website structure (e.g., 'CivicPlus Agenda Center')")
    description = models.TextField(blank=True)
    
    # Page structure selectors
    main_page_selector = models.TextField(help_text="Selector to find the main content area")
    board_section_selector = models.TextField(help_text="Selector to find board/commission sections")
    meeting_table_selector = models.TextField(help_text="Selector to find meeting tables")
    meeting_row_selector = models.TextField(help_text="Selector for individual meeting rows")
    
    # Data extraction selectors
    date_selector = models.TextField(help_text="Selector for meeting date")
    agenda_link_selector = models.TextField(help_text="Selector for agenda links")
    minutes_link_selector = models.TextField(help_text="Selector for minutes links")
    board_name_selector = models.TextField(help_text="Selector for board/commission name")
    
    # Date parsing configuration
    date_formats = models.JSONField(
        default=list,
        help_text="List of date formats to try (e.g., ['%b%d, %Y', '%b %d, %Y'])"
    )
    
    # Pagination and navigation
    next_page_selector = models.TextField(blank=True, help_text="Selector for next page link")
    has_pagination = models.BooleanField(default=False)
    
    # Additional configuration
    requires_js = models.BooleanField(default=False, help_text="Whether the site requires JavaScript")
    delay_between_requests = models.FloatField(default=1.0, help_text="Delay in seconds between requests")
    user_agent = models.CharField(max_length=200, blank=True, help_text="Custom User-Agent string")
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class CountyScrapingProfile(models.Model):
    """Profile for scraping configuration specific to a county"""
    county = models.ForeignKey('municipalities.County', on_delete=models.CASCADE)
    website_structure = models.ForeignKey(WebsiteStructure, on_delete=models.CASCADE)
    
    # County-specific configuration
    base_urls = models.JSONField(
        default=list,
        help_text="List of base URLs to scrape for this county"
    )
    
    # Board/Commission configuration
    boards_to_monitor = models.JSONField(
        default=list,
        help_text="List of board/commission names to monitor"
    )
    
    # Scraping schedule
    scraping_frequency_hours = models.IntegerField(default=24)
    max_meetings_per_scrape = models.IntegerField(default=50, help_text="Limit meetings per scraping run")
    only_latest_meetings = models.BooleanField(default=True, help_text="Only scrape latest meetings")
    days_lookback = models.IntegerField(default=30, help_text="Days to look back for meetings")
    
    # Data processing configuration
    extract_dollar_amounts = models.BooleanField(default=True)
    extract_company_names = models.BooleanField(default=True)
    extract_project_keywords = models.BooleanField(default=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['county', 'website_structure']
        ordering = ['county', 'website_structure']

    def __str__(self):
        return f"{self.county.name} - {self.website_structure.name}"