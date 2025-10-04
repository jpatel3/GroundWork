from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    EconomicActivityIndexViewSet, SectorAnalysisViewSet, 
    CompanyAnalysisViewSet, TrendAnalysisViewSet, 
    UserDashboardViewSet, ReportViewSet
)

router = DefaultRouter()
router.register(r'activity-index', EconomicActivityIndexViewSet)
router.register(r'sector-analysis', SectorAnalysisViewSet)
router.register(r'company-analysis', CompanyAnalysisViewSet)
router.register(r'trends', TrendAnalysisViewSet)
router.register(r'dashboard', UserDashboardViewSet)
router.register(r'reports', ReportViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
