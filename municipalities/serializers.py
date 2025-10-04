from rest_framework import serializers
from .models import County, Municipality, MunicipalityContact


class CountySerializer(serializers.ModelSerializer):
    class Meta:
        model = County
        fields = '__all__'


class MunicipalityContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = MunicipalityContact
        fields = '__all__'


class MunicipalitySerializer(serializers.ModelSerializer):
    county_name = serializers.CharField(source='county.name', read_only=True)
    contacts = MunicipalityContactSerializer(many=True, read_only=True)
    
    class Meta:
        model = Municipality
        fields = '__all__'


class MunicipalityListSerializer(serializers.ModelSerializer):
    county_name = serializers.CharField(source='county.name', read_only=True)
    
    class Meta:
        model = Municipality
        fields = ['id', 'name', 'municipality_type', 'county_name', 'population', 'website_url']
