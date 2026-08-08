from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import viewsets
from .models import Finding
from .serializers import FindingSerializer


class FindingViewSet(viewsets.ModelViewSet):
    queryset = Finding.objects.all()
    serializer_class = FindingSerializer
    filterset_fields = ['audit', 'severity', 'status']


router = DefaultRouter()
router.register(r'findings', FindingViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
