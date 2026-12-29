from rest_framework import serializers

from identity.models import Role, User, UserRole


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "code", "name", "description", "system_role"]
        read_only_fields = ["id", "system_role"]


class UserRoleSerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(source="role.code", read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)

    class Meta:
        model = UserRole
        fields = [
            "id",
            "user",
            "role",
            "role_code",
            "role_name",
            "scope_type",
            "scope_id",
            "effective_from",
            "effective_to",
        ]
        read_only_fields = ["id"]


class UserSerializer(serializers.ModelSerializer):
    roles = UserRoleSerializer(source="user_roles", many=True, read_only=True)

    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "is_active", "roles"]
        read_only_fields = ["id", "is_active"]
