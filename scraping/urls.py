from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'sources', views.ScrapingSourceViewSet)
router.register(r'jobs', views.ScrapingJobViewSet)
router.register(r'documents', views.ScrapedDocumentViewSet)
router.register(r'rules', views.ScrapingRuleViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
