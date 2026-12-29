import pytest
from rest_framework.test import APIClient

from documents.models import Document


@pytest.mark.django_db
def test_api_rejects_arbitrary_status_mutation(org, admin_user):
    client = APIClient()
    client.force_authenticate(user=admin_user)

    doc = Document.objects.create(
        organization=org,
        document_code="DOC-API-1",
        title="API Test Doc",
        owner=admin_user,
    )
    resp = client.patch(f"/api/v1/documents/{doc.id}/", {"status": "published"}, format="json")
    assert resp.status_code == 400
    assert resp.json()["error"]["code"] == "STATUS_MUTATION_FORBIDDEN"


@pytest.mark.django_db
def test_healthz_and_openapi_schema(admin_user):
    client = APIClient()
    health = client.get("/healthz/")
    assert health.status_code == 200
    assert health.json()["checks"]["database"] == "ok"

    client.force_authenticate(user=admin_user)
    schema = client.get("/api/schema/")
    assert schema.status_code == 200
