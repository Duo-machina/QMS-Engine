from django.urls import path
from .views import dashboard_home, public_frameworks, public_evidence, public_audits

urlpatterns = [
    path('', dashboard_home, name='dashboard_home'),
    path('frameworks/', public_frameworks, name='public_frameworks'),
    path('evidence/', public_evidence, name='public_evidence'),
    path('audits/', public_audits, name='public_audits'),
]
