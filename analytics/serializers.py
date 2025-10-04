from rest_framework import serializers
from .models import (
    EconomicActivityIndex, SectorAnalysis, CompanyAnalysis, 
    TrendAnalysis, UserDashboard, Report
)
from municipalities.serializers import MunicipalityListSerializer
from opportunities.serializers import CompanyListSerializer


class EconomicActivityIndexSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source='municipality.name', read_only=True)
    
    class Meta:
        model = EconomicActivityIndex
        fields = '__all__'


class SectorAnalysisSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source='municipality.name', read_only=True)
    
    class Meta:
        model = SectorAnalysis
        fields = '__all__'


class CompanyAnalysisSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='company.name', read_only=True)
    municipality_name = serializers.CharField(source='municipality.name', read_only=True)
    
    class Meta:
        model = CompanyAnalysis
        fields = '__all__'


class TrendAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrendAnalysis
        fields = '__all__'


class UserDashboardSerializer(serializers.ModelSerializer):
    municipalities = MunicipalityListSerializer(many=True, read_only=True)
    
    class Meta:
        model = UserDashboard
        fields = '__all__'


class ReportSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = Report
        fields = '__all__'
