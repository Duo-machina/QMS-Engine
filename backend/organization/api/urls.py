from django.urls import include, path
from rest_framework import serializers
from rest_framework.routers import DefaultRouter
from rest_framework.viewsets import ModelViewSet

from organization.models import Department, Location, Membership, Organization, Team


class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "legal_name",
            "registration_number",
            "industry",
            "timezone",
            "scope_statement",
            "status",
        ]
        read_only_fields = ["id"]


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["id", "organization", "code", "name", "parent", "description"]
        read_only_fields = ["id"]


class LocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Location
        fields = ["id", "organization", "name", "address", "operational_scope", "status"]
        read_only_fields = ["id"]


class TeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ["id", "organization", "department", "name", "description"]
        read_only_fields = ["id"]


class MembershipSerializer(serializers.ModelSerializer):
    class Meta:
        model = Membership
        fields = ["id", "user", "department", "team", "effective_from", "effective_to"]
        read_only_fields = ["id"]


class OrganizationViewSet(ModelViewSet):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer


class DepartmentViewSet(ModelViewSet):
    queryset = Department.objects.select_related("parent").all()
    serializer_class = DepartmentSerializer
    filterset_fields = ["organization", "parent"]
    search_fields = ["code", "name"]


class LocationViewSet(ModelViewSet):
    queryset = Location.objects.all()
    serializer_class = LocationSerializer
    filterset_fields = ["organization", "status"]


class TeamViewSet(ModelViewSet):
    queryset = Team.objects.select_related("department").all()
    serializer_class = TeamSerializer
    filterset_fields = ["organization", "department"]


class MembershipViewSet(ModelViewSet):
    queryset = Membership.objects.select_related("user", "department", "team").all()
    serializer_class = MembershipSerializer
    filterset_fields = ["user", "department", "team"]


router = DefaultRouter()
router.register("profiles", OrganizationViewSet, basename="organization")
router.register("departments", DepartmentViewSet, basename="department")
router.register("locations", LocationViewSet, basename="location")
router.register("teams", TeamViewSet, basename="team")
router.register("memberships", MembershipViewSet, basename="membership")

urlpatterns = [path("", include(router.urls))]
