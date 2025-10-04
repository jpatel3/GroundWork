from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Sum, Count, Avg
from django.utils import timezone
from datetime import timedelta
from .models import Company, Project, Opportunity, Alert, OpportunityView
from .serializers import (
    CompanySerializer, CompanyListSerializer, ProjectSerializer, ProjectListSerializer,
    OpportunitySerializer, OpportunityListSerializer, AlertSerializer, OpportunityViewSerializer
)


class CompanyViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Company.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'legal_name', 'industry', 'sector']
    ordering_fields = ['name', 'market_cap', 'revenue', 'created_at']
    ordering = ['name']
    filterset_fields = ['industry', 'sector', 'is_public', 'is_contractor', 'is_vendor']

    def get_serializer_class(self):
        if self.action == 'list':
            return CompanyListSerializer
        return CompanySerializer

    @action(detail=True, methods=['get'])
    def opportunities(self, request, pk=None):
        """Get opportunities for a specific company"""
        company = self.get_object()
        opportunities = company.opportunities.all().order_by('-announcement_date')
        
        # Apply filters if provided
        opportunity_type = request.query_params.get('opportunity_type')
        if opportunity_type:
            opportunities = opportunities.filter(opportunity_type=opportunity_type)
        
        municipality = request.query_params.get('municipality')
        if municipality:
            opportunities = opportunities.filter(municipality_id=municipality)
        
        # Paginate results
        from rest_framework.pagination import PageNumberPagination
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(opportunities, request)
        
        serializer = OpportunityListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    @action(detail=True, methods=['get'])
    def analytics(self, request, pk=None):
        """Get analytics data for a specific company"""
        company = self.get_object()
        
        # Get recent company analysis
        from analytics.models import CompanyAnalysis
        recent_analysis = CompanyAnalysis.objects.filter(
            company=company
        ).order_by('-date').first()
        
        # Get opportunity statistics
        opportunities = company.opportunities.all()
        total_opportunities = opportunities.count()
        total_value = opportunities.aggregate(total=Sum('amount'))['total'] or 0
        avg_value = opportunities.aggregate(avg=Avg('amount'))['avg'] or 0
        
        # Get recent opportunities
        recent_opportunities = opportunities.order_by('-announcement_date')[:10]
        recent_serializer = OpportunityListSerializer(recent_opportunities, many=True)
        
        data = {
            'company': CompanyListSerializer(company).data,
            'recent_analysis': recent_analysis,
            'statistics': {
                'total_opportunities': total_opportunities,
                'total_value': total_value,
                'average_value': avg_value,
            },
            'recent_opportunities': recent_serializer.data,
        }
        
        return Response(data)


class ProjectViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Project.objects.select_related('municipality', 'municipality__county', 'primary_contractor')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description', 'municipality__name']
    ordering_fields = ['name', 'start_date', 'end_date', 'estimated_cost', 'created_at']
    ordering = ['-created_at']
    filterset_fields = ['municipality', 'project_type', 'status', 'primary_contractor']

    def get_serializer_class(self):
        if self.action == 'list':
            return ProjectListSerializer
        return ProjectSerializer

    @action(detail=True, methods=['get'])
    def opportunities(self, request, pk=None):
        """Get opportunities for a specific project"""
        project = self.get_object()
        opportunities = project.opportunities.all().order_by('-announcement_date')
        
        serializer = OpportunityListSerializer(opportunities, many=True)
        return Response(serializer.data)


class OpportunityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Opportunity.objects.select_related(
        'municipality', 'municipality__county', 'project', 'primary_company'
    ).prefetch_related('companies')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description', 'municipality__name', 'source_text']
    ordering_fields = ['title', 'amount', 'announcement_date', 'deadline_date', 'confidence_score', 'created_at']
    ordering = ['-announcement_date']
    filterset_fields = [
        'municipality', 'opportunity_type', 'priority', 'confidence_level', 
        'is_verified', 'primary_company'
    ]

    def get_serializer_class(self):
        if self.action == 'list':
            return OpportunityListSerializer
        return OpportunitySerializer

    @action(detail=False, methods=['get'])
    def high_value(self, request):
        """Get high-value opportunities"""
        min_amount = request.query_params.get('min_amount', 100000)  # Default $100K
        try:
            min_amount = float(min_amount)
        except ValueError:
            min_amount = 100000
        
        opportunities = self.get_queryset().filter(
            amount__gte=min_amount
        ).order_by('-amount')
        
        # Paginate results
        from rest_framework.pagination import PageNumberPagination
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(opportunities, request)
        
        serializer = OpportunityListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent opportunities"""
        days_back = request.query_params.get('days_back', 30)
        try:
            days = int(days_back)
            start_date = timezone.now().date() - timedelta(days=days)
            opportunities = self.get_queryset().filter(announcement_date__gte=start_date)
        except ValueError:
            opportunities = self.get_queryset()
        
        opportunities = opportunities.order_by('-announcement_date')
        
        # Paginate results
        from rest_framework.pagination import PageNumberPagination
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(opportunities, request)
        
        serializer = OpportunityListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get opportunities grouped by type"""
        opportunities = self.get_queryset()
        
        # Group by opportunity type
        type_stats = opportunities.values('opportunity_type').annotate(
            count=Count('id'),
            total_amount=Sum('amount'),
            avg_amount=Avg('amount')
        ).order_by('-count')
        
        return Response(type_stats)

    @action(detail=False, methods=['get'])
    def by_municipality(self, request):
        """Get opportunities grouped by municipality"""
        opportunities = self.get_queryset()
        
        # Group by municipality
        municipality_stats = opportunities.values(
            'municipality__name', 'municipality__county__name'
        ).annotate(
            count=Count('id'),
            total_amount=Sum('amount'),
            avg_amount=Avg('amount')
        ).order_by('-count')
        
        return Response(municipality_stats)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def view(self, request, pk=None):
        """Record a user view of an opportunity"""
        opportunity = self.get_object()
        user = request.user
        
        # Create or update view record
        view, created = OpportunityView.objects.get_or_create(
            user=user,
            opportunity=opportunity,
            defaults={'viewed_at': timezone.now()}
        )
        
        if not created:
            view.viewed_at = timezone.now()
            view.save()
        
        return Response({'status': 'view recorded'})

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def favorite(self, request, pk=None):
        """Toggle favorite status for an opportunity"""
        opportunity = self.get_object()
        opportunity.is_favorite = not opportunity.is_favorite
        opportunity.save()
        
        return Response({
            'is_favorite': opportunity.is_favorite,
            'status': 'favorite toggled'
        })


class AlertViewSet(viewsets.ModelViewSet):
    queryset = Alert.objects.all()
    serializer_class = AlertSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at', 'last_triggered']
    ordering = ['-created_at']
    filterset_fields = ['alert_type', 'is_active', 'email_enabled']

    def get_queryset(self):
        return Alert.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        """Test an alert to see what opportunities would match"""
        alert = self.get_object()
        
        # Build query based on alert criteria
        opportunities = Opportunity.objects.all()
        
        if alert.municipalities.exists():
            opportunities = opportunities.filter(municipality__in=alert.municipalities.all())
        
        if alert.opportunity_types:
            opportunities = opportunities.filter(opportunity_type__in=alert.opportunity_types)
        
        if alert.min_amount:
            opportunities = opportunities.filter(amount__gte=alert.min_amount)
        
        if alert.max_amount:
            opportunities = opportunities.filter(amount__lte=alert.max_amount)
        
        if alert.companies.exists():
            opportunities = opportunities.filter(companies__in=alert.companies.all())
        
        if alert.keywords:
            keyword_query = Q()
            for keyword in alert.keywords:
                keyword_query |= Q(title__icontains=keyword) | Q(description__icontains=keyword)
            opportunities = opportunities.filter(keyword_query)
        
        # Get recent opportunities (last 30 days)
        recent_date = timezone.now().date() - timedelta(days=30)
        opportunities = opportunities.filter(announcement_date__gte=recent_date)
        
        # Limit to 50 results
        opportunities = opportunities[:50]
        
        serializer = OpportunityListSerializer(opportunities, many=True)
        return Response({
            'alert': AlertSerializer(alert).data,
            'matching_opportunities': serializer.data,
            'total_matches': opportunities.count()
        })


class OpportunityViewViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = OpportunityView.objects.all()
    serializer_class = OpportunityViewSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    ordering_fields = ['viewed_at', 'time_spent_seconds']
    ordering = ['-viewed_at']

    def get_queryset(self):
        return OpportunityView.objects.filter(user=self.request.user)