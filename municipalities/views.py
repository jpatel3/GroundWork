from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import County, Municipality, MunicipalityContact
from .serializers import CountySerializer, MunicipalitySerializer, MunicipalityListSerializer, MunicipalityContactSerializer


class CountyViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = County.objects.all()
    serializer_class = CountySerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'code']
    ordering_fields = ['name', 'population']
    ordering = ['name']


class MunicipalityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Municipality.objects.select_related('county').prefetch_related('contacts')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'municipality_type']
    ordering_fields = ['name', 'population', 'created_at']
    ordering = ['county', 'name']
    filterset_fields = ['county', 'municipality_type', 'scraping_enabled']

    def get_serializer_class(self):
        if self.action == 'list':
            return MunicipalityListSerializer
        return MunicipalitySerializer

    @action(detail=True, methods=['get'])
    def meetings(self, request, pk=None):
        """Get meetings for a specific municipality"""
        municipality = self.get_object()
        meetings = municipality.meetings.all().order_by('-scheduled_date')
        
        # Apply filters if provided
        meeting_type = request.query_params.get('meeting_type')
        if meeting_type:
            meetings = meetings.filter(meeting_type=meeting_type)
        
        status_filter = request.query_params.get('status')
        if status_filter:
            meetings = meetings.filter(status=status_filter)
        
        # Paginate results
        from rest_framework.pagination import PageNumberPagination
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(meetings, request)
        
        from meetings.serializers import MeetingListSerializer
        serializer = MeetingListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    @action(detail=True, methods=['get'])
    def opportunities(self, request, pk=None):
        """Get opportunities for a specific municipality"""
        municipality = self.get_object()
        opportunities = municipality.opportunities.all().order_by('-announcement_date')
        
        # Apply filters if provided
        opportunity_type = request.query_params.get('opportunity_type')
        if opportunity_type:
            opportunities = opportunities.filter(opportunity_type=opportunity_type)
        
        min_amount = request.query_params.get('min_amount')
        if min_amount:
            opportunities = opportunities.filter(amount__gte=min_amount)
        
        max_amount = request.query_params.get('max_amount')
        if max_amount:
            opportunities = opportunities.filter(amount__lte=max_amount)
        
        # Paginate results
        from rest_framework.pagination import PageNumberPagination
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(opportunities, request)
        
        from opportunities.serializers import OpportunityListSerializer
        serializer = OpportunityListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    @action(detail=True, methods=['get'])
    def analytics(self, request, pk=None):
        """Get analytics data for a specific municipality"""
        municipality = self.get_object()
        
        # Get recent economic activity index
        from analytics.models import EconomicActivityIndex
        recent_activity = EconomicActivityIndex.objects.filter(
            municipality=municipality
        ).order_by('-date').first()
        
        # Get sector analysis
        from analytics.models import SectorAnalysis
        sector_analysis = SectorAnalysis.objects.filter(
            municipality=municipality
        ).order_by('-date', '-total_amount')[:10]
        
        from analytics.serializers import SectorAnalysisSerializer
        sector_serializer = SectorAnalysisSerializer(sector_analysis, many=True)
        
        data = {
            'municipality': MunicipalityListSerializer(municipality).data,
            'recent_activity': EconomicActivityIndexSerializer(recent_activity).data if recent_activity else None,
            'sector_analysis': sector_serializer.data,
        }
        
        return Response(data)


class MunicipalityContactViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MunicipalityContact.objects.select_related('municipality')
    serializer_class = MunicipalityContactSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'title', 'organization']
    ordering_fields = ['name', 'title', 'is_primary']
    ordering = ['municipality', 'is_primary', 'name']
    filterset_fields = ['municipality', 'contact_type', 'is_primary']