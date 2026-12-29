from pathlib import Path

import pytest
from django.conf import settings

from core.services import ResourceLockedError
from frameworks.models import FrameworkEdition, FrameworkRelationship
from frameworks.services.importer import import_framework_pack, import_ims_mappings


@pytest.mark.django_db
@pytest.mark.parametrize(
    "pack_rel",
    [
        "framework_packs/iso-9001-2026/pack.yaml",
        "framework_packs/iso-iec-27001-2022/pack.yaml",
        "framework_packs/iso-14001-2026/pack.yaml",
    ],
)
def test_framework_pack_dry_run_and_import(org, admin_user, pack_rel):
    pack_path = Path(settings.REPO_ROOT) / pack_rel
    dry = import_framework_pack(pack_path, dry_run=True, actor=admin_user)
    assert dry["dry_run"] is True
    assert dry["counts"]["clauses"] > 0
    assert dry["counts"]["requirements"] > 0

    committed = import_framework_pack(
        pack_path, dry_run=False, install=True, actor=admin_user, organization=org
    )
    assert committed["installed_for"] == org.name

    # Re-importing an immutable edition must be rejected
    with pytest.raises(ResourceLockedError):
        import_framework_pack(pack_path, dry_run=False, actor=admin_user, organization=org)


@pytest.mark.django_db
def test_ims_cross_framework_mappings(org, admin_user):
    for rel in [
        "framework_packs/iso-9001-2026/pack.yaml",
        "framework_packs/iso-iec-27001-2022/pack.yaml",
        "framework_packs/iso-14001-2026/pack.yaml",
    ]:
        import_framework_pack(
            Path(settings.REPO_ROOT) / rel, install=True, actor=admin_user, organization=org
        )

    created = import_ims_mappings(
        Path(settings.REPO_ROOT) / "framework_packs/mappings/ims-common.yaml", actor=admin_user
    )
    assert created >= 10
    assert FrameworkEdition.objects.count() == 3
    assert FrameworkRelationship.objects.count() == created
