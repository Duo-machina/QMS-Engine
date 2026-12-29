from django.urls import include, path
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from identity.api.serializers import RoleSerializer, UserSerializer
from identity.models import Role, User
from identity.permissions import IsAdminOrIMSManager
from identity.services import deactivate_user


class UserViewSet(ReadOnlyModelViewSet):
    queryset = User.objects.prefetch_related("user_roles__role").all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["email", "first_name", "last_name"]
    filterset_fields = ["is_active"]

    @action(detail=False, methods=["get"])
    def me(self, request):
        return Response(self.get_serializer(request.user).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrIMSManager])
    def deactivate(self, request, pk=None):
        user = self.get_object()
        reason = request.data.get("reason", "")
        deactivate_user(user=user, actor=request.user, reason=reason)
        return Response(self.get_serializer(user).data)


class RoleViewSet(ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated]


router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("roles", RoleViewSet, basename="role")

urlpatterns = [path("", include(router.urls))]
