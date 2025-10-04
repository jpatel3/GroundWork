from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CountyViewSet, MunicipalityViewSet, MunicipalityContactViewSet

router = DefaultRouter()
router.register(r'counties', CountyViewSet)
router.register(r'municipalities', MunicipalityViewSet)
router.register(r'contacts', MunicipalityContactViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
