from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('', include('complianceworkflow.dashboard.urls')),
    path('admin/', admin.site.urls),
    path('api/organization/', include('organization.urls')),
    path('api/framework/', include('framework.urls')),
    path('api/evidence/', include('evidence.urls')),
    path('api/risk/', include('risk.urls')),
    path('api/audit/', include('audit.urls')),
    path('api/findings/', include('findings.urls')),
    path('api/capa/', include('capa.urls')),
    path('api/knowledge/', include('knowledge.urls')),
    path('api/assessment/', include('assessment.urls')),
    path('api/policy/', include('policy.urls')),
    path('api/monitoring/', include('monitoring.urls')),
    path('api/workflow/', include('workflow.urls')),
]
