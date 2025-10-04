from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CompanyViewSet, ProjectViewSet, OpportunityViewSet, 
    AlertViewSet, OpportunityViewViewSet
)

router = DefaultRouter()
router.register(r'companies', CompanyViewSet)
router.register(r'projects', ProjectViewSet)
router.register(r'opportunities', OpportunityViewSet)
router.register(r'alerts', AlertViewSet)
router.register(r'views', OpportunityViewViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
