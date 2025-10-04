from rest_framework import serializers
from .models import Meeting, Document, AgendaItem, MeetingAttendee
from municipalities.serializers import MunicipalityListSerializer


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = '__all__'


class AgendaItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgendaItem
        fields = '__all__'


class MeetingAttendeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MeetingAttendee
        fields = '__all__'


class MeetingSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source='municipality.name', read_only=True)
    municipality_type = serializers.CharField(source='municipality.municipality_type', read_only=True)
    county_name = serializers.CharField(source='municipality.county.name', read_only=True)
    documents = DocumentSerializer(many=True, read_only=True)
    agenda_items = AgendaItemSerializer(many=True, read_only=True)
    attendees = MeetingAttendeeSerializer(many=True, read_only=True)
    
    class Meta:
        model = Meeting
        fields = '__all__'


class MeetingListSerializer(serializers.ModelSerializer):
    municipality_name = serializers.CharField(source='municipality.name', read_only=True)
    county_name = serializers.CharField(source='municipality.county.name', read_only=True)
    
    class Meta:
        model = Meeting
        fields = [
            'id', 'title', 'meeting_type', 'scheduled_date', 'status', 
            'municipality_name', 'county_name', 'location', 'is_virtual'
        ]
