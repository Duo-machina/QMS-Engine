from __future__ import annotations

import hashlib
import mimetypes
import re
import uuid
from pathlib import Path
from typing import Any, BinaryIO

from django.conf import settings
from django.core.files.storage import default_storage

from core.services.exceptions import DomainValidationError

_SAFE_NAME_RE = re.compile(r"[^a-zA-Z0-9._-]+")


def sanitize_filename(filename: str) -> str:
    base = Path(filename).name
    cleaned = _SAFE_NAME_RE.sub("_", base).strip("._")
    return cleaned or "upload.bin"


def validate_upload_metadata(
    filename: str, size_bytes: int, mime_type: str = ""
) -> tuple[str, str]:
    """Validate file extension, size limit, and normalize MIME type."""
    ext = Path(filename).suffix.lower()
    if ext not in settings.ALLOWED_UPLOAD_EXTENSIONS:
        raise DomainValidationError(
            f"File extension '{ext or '(none)'}' is not allowed.",
            details={"allowed_extensions": sorted(settings.ALLOWED_UPLOAD_EXTENSIONS)},
        )
    if size_bytes <= 0:
        raise DomainValidationError("Uploaded file must not be empty.")
    if size_bytes > settings.MAX_UPLOAD_SIZE_BYTES:
        raise DomainValidationError(
            f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_BYTES} bytes.",
            details={"size_bytes": size_bytes, "max_bytes": settings.MAX_UPLOAD_SIZE_BYTES},
        )
    guessed, _ = mimetypes.guess_type(filename)
    normalized_mime = mime_type or guessed or "application/octet-stream"
    return sanitize_filename(filename), normalized_mime


def compute_sha256(file_obj: BinaryIO) -> tuple[str, int]:
    """Compute SHA-256 hex digest and byte length without closing file_obj."""
    hasher = hashlib.sha256()
    total = 0
    file_obj.seek(0)
    for chunk in iter(lambda: file_obj.read(65536), b""):
        hasher.update(chunk)
        total += len(chunk)
    file_obj.seek(0)
    return hasher.hexdigest(), total


def build_storage_key(prefix: str, filename: str) -> str:
    safe_name = sanitize_filename(filename)
    return f"{prefix}/{uuid.uuid4().hex}_{safe_name}"


def save_uploaded_file(
    prefix: str, file_obj: BinaryIO, original_filename: str, mime_type: str = ""
) -> dict[str, Any]:
    """Validate, hash, and persist an uploaded file via the configured Django storage."""
    checksum, size_bytes = compute_sha256(file_obj)
    safe_name, normalized_mime = validate_upload_metadata(original_filename, size_bytes, mime_type)
    storage_key = build_storage_key(prefix, safe_name)
    stored_key = default_storage.save(storage_key, file_obj)
    return {
        "storage_key": stored_key,
        "checksum_sha256": checksum,
        "size_bytes": size_bytes,
        "mime_type": normalized_mime,
        "original_filename": safe_name,
    }


def verify_stored_object(storage_key: str) -> dict[str, Any]:
    """Verify an object exists in storage, compute SHA-256, and check metadata."""
    if not default_storage.exists(storage_key):
        raise DomainValidationError(
            "Referenced storage object does not exist.",
            details={"storage_key": storage_key},
        )
    with default_storage.open(storage_key, "rb") as handle:
        checksum, size_bytes = compute_sha256(handle)
    safe_name, normalized_mime = validate_upload_metadata(Path(storage_key).name, size_bytes)
    return {
        "storage_key": storage_key,
        "checksum_sha256": checksum,
        "size_bytes": size_bytes,
        "mime_type": normalized_mime,
        "original_filename": safe_name,
    }


def generate_presigned_upload_target(
    storage_key: str, mime_type: str = "application/octet-stream"
) -> dict[str, Any]:
    """Generate a presigned PUT URL when S3/MinIO is active, or a local ticket otherwise."""
    if not settings.USE_S3_STORAGE:
        return {
            "mode": "server",
            "storage_key": storage_key,
            "upload_url": None,
            "method": "POST",
        }
    import boto3
    from botocore.config import Config

    endpoint = settings.S3_PUBLIC_ENDPOINT_URL or settings.S3_ENDPOINT_URL
    client = boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=settings.S3_ACCESS_KEY_ID,
        aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
        region_name=settings.S3_REGION_NAME,
        config=Config(signature_version="s3v4"),
    )
    url = client.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": settings.S3_BUCKET_NAME,
            "Key": storage_key,
            "ContentType": mime_type,
        },
        ExpiresIn=900,
    )
    return {
        "mode": "s3_presigned",
        "storage_key": storage_key,
        "upload_url": url,
        "method": "PUT",
        "expires_in_seconds": 900,
    }
