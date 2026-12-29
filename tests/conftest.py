import pytest

from identity.models import SystemRoleCode, User
from identity.services import assign_role, seed_system_roles
from organization.models import Organization


@pytest.fixture
def org(db):
    return Organization.objects.create(name="Test Organization", timezone="UTC")


@pytest.fixture
def roles(db):
    return {r.code: r for r in seed_system_roles()}


@pytest.fixture
def admin_user(db, roles):
    user = User.objects.create_superuser(email="admin@example.test", password="StrongPassword123!")
    assign_role(user=user, role=roles[SystemRoleCode.SYSTEM_ADMIN], actor=user)
    return user


@pytest.fixture
def doc_controller(db, admin_user, roles):
    user = User.objects.create_user(email="docctrl@example.test", password="StrongPassword123!")
    assign_role(user=user, role=roles[SystemRoleCode.DOCUMENT_CONTROLLER], actor=admin_user)
    return user


@pytest.fixture
def lead_auditor(db, admin_user, roles):
    user = User.objects.create_user(email="lead@example.test", password="StrongPassword123!")
    assign_role(user=user, role=roles[SystemRoleCode.LEAD_AUDITOR], actor=admin_user)
    return user


@pytest.fixture
def process_owner(db, admin_user, roles):
    user = User.objects.create_user(email="owner@example.test", password="StrongPassword123!")
    assign_role(user=user, role=roles[SystemRoleCode.PROCESS_OWNER], actor=admin_user)
    return user
