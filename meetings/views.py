from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import timedelta
from .models import Meeting, Document, AgendaItem, MeetingAttendee
from .serializers import MeetingSerializer, MeetingListSerializer, DocumentSerializer, AgendaItemSerializer, MeetingAttendeeSerializer


class MeetingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Meeting.objects.select_related('municipality', 'municipality__county').prefetch_related('documents', 'agenda_items', 'attendees')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description', 'municipality__name']
    ordering_fields = ['scheduled_date', 'created_at', 'title']
    ordering = ['-scheduled_date']
    filterset_fields = ['municipality', 'meeting_type', 'status', 'is_virtual']

    def get_serializer_class(self):
        if self.action == 'list':
            return MeetingListSerializer
        return MeetingSerializer

    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming meetings"""
        now = timezone.now()
        upcoming_meetings = self.get_queryset().filter(
            scheduled_date__gte=now,
            status__in=['scheduled', 'in_progress']
        ).order_by('scheduled_date')
        
        # Apply additional filters
        days_ahead = request.query_params.get('days_ahead', 30)
        if days_ahead:
            try:
                days = int(days_ahead)
                end_date = now + timedelta(days=days)
                upcoming_meetings = upcoming_meetings.filter(scheduled_date__lte=end_date)
            except ValueError:
                pass
        
        # Paginate results
        from rest_framework.pagination import PageNumberPagination
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(upcoming_meetings, request)
        
        serializer = MeetingListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent meetings"""
        now = timezone.now()
        recent_meetings = self.get_queryset().filter(
            scheduled_date__lt=now,
            status='completed'
        ).order_by('-scheduled_date')
        
        # Apply additional filters
        days_back = request.query_params.get('days_back', 30)
        if days_back:
            try:
                days = int(days_back)
                start_date = now - timedelta(days=days)
                recent_meetings = recent_meetings.filter(scheduled_date__gte=start_date)
            except ValueError:
                pass
        
        # Paginate results
        from rest_framework.pagination import PageNumberPagination
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(recent_meetings, request)
        
        serializer = MeetingListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    @action(detail=True, methods=['get'])
    def documents(self, request, pk=None):
        """Get documents for a specific meeting"""
        meeting = self.get_object()
        documents = meeting.documents.all().order_by('-created_at')
        
        # Apply filters if provided
        document_type = request.query_params.get('document_type')
        if document_type:
            documents = documents.filter(document_type=document_type)
        
        is_processed = request.query_params.get('is_processed')
        if is_processed is not None:
            documents = documents.filter(is_processed=is_processed.lower() == 'true')
        
        serializer = DocumentSerializer(documents, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def agenda_items(self, request, pk=None):
        """Get agenda items for a specific meeting"""
        meeting = self.get_object()
        agenda_items = meeting.agenda_items.all().order_by('item_number', 'id')
        
        # Apply filters if provided
        status_filter = request.query_params.get('status')
        if status_filter:
            agenda_items = agenda_items.filter(status=status_filter)
        
        serializer = AgendaItemSerializer(agenda_items, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def attendees(self, request, pk=None):
        """Get attendees for a specific meeting"""
        meeting = self.get_object()
        attendees = meeting.attendees.all().order_by('attendee_type', 'name')
        
        # Apply filters if provided
        attendee_type = request.query_params.get('attendee_type')
        if attendee_type:
            attendees = attendees.filter(attendee_type=attendee_type)
        
        was_present = request.query_params.get('was_present')
        if was_present is not None:
            attendees = attendees.filter(was_present=was_present.lower() == 'true')
        
        serializer = MeetingAttendeeSerializer(attendees, many=True)
        return Response(serializer.data)


class DocumentViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Document.objects.select_related('meeting', 'meeting__municipality')
    serializer_class = DocumentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description', 'raw_content']
    ordering_fields = ['created_at', 'title', 'file_size']
    ordering = ['-created_at']
    filterset_fields = ['meeting', 'document_type', 'is_processed', 'file_type']

    @action(detail=True, methods=['get'])
    def content(self, request, pk=None):
        """Get processed content of a document"""
        document = self.get_object()
        
        if not document.is_processed:
            return Response({
                'error': 'Document has not been processed yet'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'title': document.title,
            'raw_content': document.raw_content,
            'processed_content': document.processed_content,
            'file_url': document.file_url
        })


class AgendaItemViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AgendaItem.objects.select_related('meeting', 'meeting__municipality')
    serializer_class = AgendaItemSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description']
    ordering_fields = ['item_number', 'title', 'created_at']
    ordering = ['meeting', 'item_number']
    filterset_fields = ['meeting', 'status', 'is_processed']


class MeetingAttendeeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MeetingAttendee.objects.select_related('meeting', 'meeting__municipality')
    serializer_class = MeetingAttendeeSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'title', 'organization']
    ordering_fields = ['name', 'title', 'attendee_type']
    ordering = ['meeting', 'attendee_type', 'name']
    filterset_fields = ['meeting', 'attendee_type', 'was_present']