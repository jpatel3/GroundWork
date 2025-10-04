from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MeetingViewSet, DocumentViewSet, AgendaItemViewSet, MeetingAttendeeViewSet

router = DefaultRouter()
router.register(r'meetings', MeetingViewSet)
router.register(r'documents', DocumentViewSet)
router.register(r'agenda-items', AgendaItemViewSet)
router.register(r'attendees', MeetingAttendeeViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
