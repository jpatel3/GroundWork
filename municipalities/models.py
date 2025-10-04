from django.db import models
from django.core.validators import RegexValidator


class County(models.Model):
    """Represents a county in New Jersey"""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True, validators=[RegexValidator(r'^[A-Z]{2,3}$')])
    population = models.PositiveIntegerField(null=True, blank=True)
    area_sq_miles = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    website_url = models.URLField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Counties"
        ordering = ['name']

    def __str__(self):
        return self.name


class Municipality(models.Model):
    """Represents a municipality (township, city, borough, etc.) in New Jersey"""
    MUNICIPALITY_TYPES = [
        ('city', 'City'),
        ('township', 'Township'),
        ('borough', 'Borough'),
        ('village', 'Village'),
        ('town', 'Town'),
    ]

    name = models.CharField(max_length=200)
    municipality_type = models.CharField(max_length=20, choices=MUNICIPALITY_TYPES)
    county = models.ForeignKey(County, on_delete=models.CASCADE, related_name='municipalities')
    population = models.PositiveIntegerField(null=True, blank=True)
    area_sq_miles = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Contact information
    website_url = models.URLField(max_length=500, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    
    # Geographic data (simplified for now - can be enhanced later with PostGIS)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    
    # Meeting information
    meeting_schedule = models.JSONField(default=dict, blank=True)  # e.g., {"frequency": "bi-weekly", "days": ["1st Wednesday", "3rd Wednesday"]}
    agenda_url_pattern = models.URLField(max_length=500, blank=True)
    minutes_url_pattern = models.URLField(max_length=500, blank=True)
    
    # Scraping configuration
    scraping_config = models.JSONField(default=dict, blank=True)
    last_scraped = models.DateTimeField(null=True, blank=True)
    scraping_enabled = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['name', 'county']
        ordering = ['county', 'name']

    def __str__(self):
        return f"{self.name} {self.get_municipality_type_display()}, {self.county.name}"

    @property
    def full_name(self):
        return f"{self.name} {self.get_municipality_type_display()}"

    @property
    def display_name(self):
        return f"{self.full_name}, {self.county.name} County"


class MunicipalityContact(models.Model):
    """Contact information for municipality officials"""
    CONTACT_TYPES = [
        ('mayor', 'Mayor'),
        ('manager', 'Manager'),
        ('clerk', 'Clerk'),
        ('council_president', 'Council President'),
        ('other', 'Other'),
    ]

    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name='contacts')
    name = models.CharField(max_length=200)
    title = models.CharField(max_length=100)
    contact_type = models.CharField(max_length=20, choices=CONTACT_TYPES)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['municipality', 'is_primary', 'name']

    def __str__(self):
        return f"{self.name} - {self.title} ({self.municipality.name})"