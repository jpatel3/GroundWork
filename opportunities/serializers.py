from rest_framework import serializers
from .models import Company, Project, Opportunity, Alert, OpportunityView
from municipalities.serializers import MunicipalityListSerializer
from meetings.serializers import MeetingListSerializer


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = '__all__'


class CompanyListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ['id', 'name', 'industry', 'sector', 'is_public', 'stock_ticker']


class ProjectSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source='municipality.name', read_only=True)
    county_name = serializers.CharField(source='municipality.county.name', read_only=True)
    primary_contractor_name = serializers.CharField(source='primary_contractor.name', read_only=True)
    
    class Meta:
        model = Project
        fields = '__all__'


class ProjectListSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source='municipality.name', read_only=True)
    county_name = serializers.CharField(source='municipality.county.name', read_only=True)
    
    class Meta:
        model = Project
        fields = [
            'id', 'name', 'project_type', 'status', 'municipality_name', 
            'county_name', 'estimated_cost', 'start_date', 'end_date'
        ]


class OpportunitySerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source='municipality.name', read_only=True)
    county_name = serializers.CharField(source='municipality.county.name', read_only=True)
    project_name = serializers.CharField(source='project.name', read_only=True)
    companies = CompanyListSerializer(many=True, read_only=True)
    primary_company_name = serializers.CharField(source='primary_company.name', read_only=True)
    
    class Meta:
        model = Opportunity
        fields = '__all__'


class OpportunityListSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source='municipality.name', read_only=True)
    county_name = serializers.CharField(source='municipality.county.name', read_only=True)
    primary_company_name = serializers.CharField(source='primary_company.name', read_only=True)
    
    class Meta:
        model = Opportunity
        fields = [
            'id', 'title', 'opportunity_type', 'amount', 'municipality_name', 
            'county_name', 'announcement_date', 'deadline_date', 'priority', 
            'confidence_score', 'is_verified', 'primary_company_name'
        ]


class AlertSerializer(serializers.ModelSerializer):
    municipalities = MunicipalityListSerializer(many=True, read_only=True)
    companies = CompanyListSerializer(many=True, read_only=True)
    
    class Meta:
        model = Alert
        fields = '__all__'


class OpportunityViewSerializer(serializers.ModelSerializer):
    opportunity_title = serializers.CharField(source='opportunity.title', read_only=True)
    
    class Meta:
        model = OpportunityView
        fields = '__all__'
