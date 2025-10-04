from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import timedelta, date
from .models import (
    EconomicActivityIndex, SectorAnalysis, CompanyAnalysis, 
    TrendAnalysis, UserDashboard, Report
)
from .serializers import (
    EconomicActivityIndexSerializer, SectorAnalysisSerializer, 
    CompanyAnalysisSerializer, TrendAnalysisSerializer, 
    UserDashboardSerializer, ReportSerializer
)


class EconomicActivityIndexViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = EconomicActivityIndex.objects.select_related('municipality')
    serializer_class = EconomicActivityIndexSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ['date', 'overall_score', 'total_amount']
    ordering = ['-date']
    filterset_fields = ['municipality', 'date']

    @action(detail=False, methods=['get'])
    def latest(self, request):
        """Get latest activity index for all municipalities"""
        latest_indexes = []
        municipalities = request.query_params.getlist('municipality')
        
        if municipalities:
            queryset = self.get_queryset().filter(municipality_id__in=municipalities)
        else:
            queryset = self.get_queryset()
        
        # Get latest index for each municipality
        for municipality in queryset.values('municipality').distinct():
            latest = queryset.filter(
                municipality_id=municipality['municipality']
            ).order_by('-date').first()
            if latest:
                latest_indexes.append(latest)
        
        serializer = EconomicActivityIndexSerializer(latest_indexes, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def trends(self, request):
        """Get trend data for activity indexes"""
        municipality = request.query_params.get('municipality')
        days_back = int(request.query_params.get('days_back', 90))
        
        queryset = self.get_queryset()
        if municipality:
            queryset = queryset.filter(municipality_id=municipality)
        
        # Get data for the specified period
        start_date = timezone.now().date() - timedelta(days=days_back)
        queryset = queryset.filter(date__gte=start_date).order_by('date')
        
        serializer = EconomicActivityIndexSerializer(queryset, many=True)
        return Response(serializer.data)


class SectorAnalysisViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SectorAnalysis.objects.select_related('municipality')
    serializer_class = SectorAnalysisSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ['date', 'total_amount', 'growth_rate']
    ordering = ['-date']
    filterset_fields = ['municipality', 'sector', 'date']

    @action(detail=False, methods=['get'])
    def top_sectors(self, request):
        """Get top performing sectors"""
        municipality = request.query_params.get('municipality')
        days_back = int(request.query_params.get('days_back', 30))
        
        queryset = self.get_queryset()
        if municipality:
            queryset = queryset.filter(municipality_id=municipality)
        
        # Get data for the specified period
        start_date = timezone.now().date() - timedelta(days=days_back)
        queryset = queryset.filter(date__gte=start_date)
        
        # Get latest analysis for each sector
        latest_analyses = []
        for sector in queryset.values('sector').distinct():
            latest = queryset.filter(
                sector=sector['sector']
            ).order_by('-date').first()
            if latest:
                latest_analyses.append(latest)
        
        # Sort by total amount
        latest_analyses.sort(key=lambda x: x.total_amount or 0, reverse=True)
        
        serializer = SectorAnalysisSerializer(latest_analyses, many=True)
        return Response(serializer.data)


class CompanyAnalysisViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CompanyAnalysis.objects.select_related('company', 'municipality')
    serializer_class = CompanyAnalysisSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ['date', 'total_value', 'win_rate', 'market_share']
    ordering = ['-date']
    filterset_fields = ['company', 'municipality', 'date']

    @action(detail=False, methods=['get'])
    def top_companies(self, request):
        """Get top performing companies"""
        municipality = request.query_params.get('municipality')
        days_back = int(request.query_params.get('days_back', 90))
        
        queryset = self.get_queryset()
        if municipality:
            queryset = queryset.filter(municipality_id=municipality)
        
        # Get data for the specified period
        start_date = timezone.now().date() - timedelta(days=days_back)
        queryset = queryset.filter(date__gte=start_date)
        
        # Get latest analysis for each company
        latest_analyses = []
        for company in queryset.values('company').distinct():
            latest = queryset.filter(
                company_id=company['company']
            ).order_by('-date').first()
            if latest:
                latest_analyses.append(latest)
        
        # Sort by total value
        latest_analyses.sort(key=lambda x: x.total_value or 0, reverse=True)
        
        serializer = CompanyAnalysisSerializer(latest_analyses, many=True)
        return Response(serializer.data)


class TrendAnalysisViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TrendAnalysis.objects.all()
    serializer_class = TrendAnalysisSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ['date', 'change_percentage', 'confidence_score']
    ordering = ['-date']
    filterset_fields = ['trend_type', 'identifier', 'is_significant']

    @action(detail=False, methods=['get'])
    def significant_trends(self, request):
        """Get significant trends"""
        trend_type = request.query_params.get('trend_type')
        days_back = int(request.query_params.get('days_back', 30))
        
        queryset = self.get_queryset().filter(is_significant=True)
        if trend_type:
            queryset = queryset.filter(trend_type=trend_type)
        
        # Get data for the specified period
        start_date = timezone.now().date() - timedelta(days=days_back)
        queryset = queryset.filter(date__gte=start_date)
        
        serializer = TrendAnalysisSerializer(queryset, many=True)
        return Response(serializer.data)


class UserDashboardViewSet(viewsets.ModelViewSet):
    queryset = UserDashboard.objects.all()
    serializer_class = UserDashboardSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserDashboard.objects.filter(user=self.request.user)

    def get_object(self):
        dashboard, created = UserDashboard.objects.get_or_create(
            user=self.request.user
        )
        return dashboard

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get dashboard summary data"""
        from opportunities.models import Opportunity
        from meetings.models import Meeting
        
        # Get user's default municipalities
        dashboard = self.get_object()
        municipalities = dashboard.default_municipalities.all()
        
        if not municipalities.exists():
            municipalities = request.user.municipality_set.all()
        
        # Get recent opportunities
        recent_opportunities = Opportunity.objects.filter(
            municipality__in=municipalities
        ).order_by('-announcement_date')[:10]
        
        # Get upcoming meetings
        upcoming_meetings = Meeting.objects.filter(
            municipality__in=municipalities,
            scheduled_date__gte=timezone.now()
        ).order_by('scheduled_date')[:10]
        
        # Get statistics
        total_opportunities = Opportunity.objects.filter(
            municipality__in=municipalities
        ).count()
        
        total_value = Opportunity.objects.filter(
            municipality__in=municipalities
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        # Get activity by type
        activity_by_type = Opportunity.objects.filter(
            municipality__in=municipalities
        ).values('opportunity_type').annotate(
            count=Count('id'),
            total_amount=Sum('amount')
        ).order_by('-count')
        
        from opportunities.serializers import OpportunityListSerializer
        from meetings.serializers import MeetingListSerializer
        
        data = {
            'municipalities': [m.name for m in municipalities],
            'recent_opportunities': OpportunityListSerializer(recent_opportunities, many=True).data,
            'upcoming_meetings': MeetingListSerializer(upcoming_meetings, many=True).data,
            'statistics': {
                'total_opportunities': total_opportunities,
                'total_value': total_value,
                'activity_by_type': list(activity_by_type),
            }
        }
        
        return Response(data)


class ReportViewSet(viewsets.ModelViewSet):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['-created_at']
    filterset_fields = ['report_type', 'is_public']

    def get_queryset(self):
        if self.request.user.is_staff:
            return Report.objects.all()
        return Report.objects.filter(
            Q(created_by=self.request.user) | Q(is_public=True)
        )

    @action(detail=True, methods=['post'])
    def generate(self, request, pk=None):
        """Generate a new report"""
        report = self.get_object()
        
        # This would typically trigger a Celery task to generate the report
        # For now, we'll just return a placeholder response
        
        return Response({
            'status': 'Report generation started',
            'report_id': report.id
        })