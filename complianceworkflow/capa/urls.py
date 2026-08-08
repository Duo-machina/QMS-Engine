from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework import viewsets
from .models import CAPA
from .serializers import CAPASerializer


class CAPAViewSet(viewsets.ModelViewSet):
    queryset = CAPA.objects.all()
    serializer_class = CAPASerializer
    filterset_fields = ['finding', 'owner', 'status', 'due_date']


router = DefaultRouter()
router.register(r'capas', CAPAViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
