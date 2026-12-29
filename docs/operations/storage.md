# Object Storage Guide

QMS Engine stores uploaded controlled documents and audit evidence using Django's storage layer (`django-storages[s3]` + `boto3`). **You are not locked into MinIO or any single cloud provider.**

Choose one of three modes via `.env`:

| Mode | `USE_S3_STORAGE` | Best For | Extra Container Needed? |
|---|---|---|---|
| **Local disk (`/media`)** | `False` | Simplest single-server setup & local dev | No |
| **Cloud S3-compatible** (Backblaze B2, Cloudflare R2, AWS S3, Hetzner) | `True` | Low-ops production with built-in durability | No (remove `minio` services) |
| **Self-hosted S3 server** (`pgsty/minio`, Garage, RustFS, SeaweedFS) | `True` | 100% self-hosted / air-gapped with S3 API | Yes |

> **Note:** MinIO is a **storage server**, not just a GUI for cloud providers. If you use Backblaze B2, Cloudflare R2, or AWS S3, you do **not** run MinIO — the cloud provider replaces it completely.

---

## Option 1: Local Disk (`/media`) — Simplest

No S3 server or cloud account required. Uploaded files are saved directly to `/app/media` on disk.

```env
USE_S3_STORAGE=False
```

If running in Docker Compose, mount a persistent volume on both `web` and `worker` so uploads survive container restarts:

```yaml
volumes:
  - media_data:/app/media
```

**Trade-offs:**
- ✅ Zero external dependencies, completely free.
- ⚠️ You must back up **both** PostgreSQL and the `media/` volume together.
- ⚠️ Designed for single-server deployments (not multi-node horizontal scaling without shared storage).

---

## Option 2: Managed S3-Compatible Cloud (Backblaze B2, Cloudflare R2, AWS S3, etc.)

Because QMS Engine speaks the standard S3 API, any S3-compatible provider works with **zero code changes**.

### Backblaze B2
```env
USE_S3_STORAGE=True
S3_ENDPOINT_URL=https://s3.<region>.backblazeb2.com
S3_PUBLIC_ENDPOINT_URL=https://s3.<region>.backblazeb2.com
S3_ACCESS_KEY_ID=<application-key-id>
S3_SECRET_ACCESS_KEY=<application-key>
S3_BUCKET_NAME=<bucket-name>
S3_REGION_NAME=<region>
```

### Cloudflare R2
```env
USE_S3_STORAGE=True
S3_ENDPOINT_URL=https://<account-id>.r2.cloudflarestorage.com
S3_PUBLIC_ENDPOINT_URL=https://<account-id>.r2.cloudflarestorage.com
S3_ACCESS_KEY_ID=<r2-access-key-id>
S3_SECRET_ACCESS_KEY=<r2-secret-access-key>
S3_BUCKET_NAME=<bucket-name>
S3_REGION_NAME=auto
```

### AWS S3
```env
USE_S3_STORAGE=True
S3_ENDPOINT_URL=https://s3.<region>.amazonaws.com
S3_PUBLIC_ENDPOINT_URL=https://s3.<region>.amazonaws.com
S3_ACCESS_KEY_ID=<aws-access-key-id>
S3_SECRET_ACCESS_KEY=<aws-secret-access-key>
S3_BUCKET_NAME=<bucket-name>
S3_REGION_NAME=<region>
```

When using a cloud provider, remove or disable the `minio` and `minio-init` services from `docker-compose.yml` and remove `minio` from `depends_on` on `web` and `worker`.

---

## Option 3: Self-Hosted Open-Source S3 Server

MinIO removed its official `minio/minio` and `minio/mc` images from Docker Hub and restricted anonymous pulls on Quay.io. The default `docker-compose.yml` uses the community drop-in mirror (`pgsty/minio` and `pgsty/mc`) for local development.

Other actively maintained open-source S3 alternatives:

- **Garage** — Lightweight Rust S3 server built specifically for self-hosters (AGPL-3.0). Strong choice for single-node or small multi-node production.
- **RustFS** — Apache 2.0 drop-in S3 server with a web console; great for local dev and single-node setups.
- **SeaweedFS** — Mature distributed object storage if you expect large file volumes.

All of them use the same `.env` variables:

```env
USE_S3_STORAGE=True
S3_ENDPOINT_URL=http://<service-name>:<port>
S3_PUBLIC_ENDPOINT_URL=http://localhost:<port>
S3_ACCESS_KEY_ID=<access-key>
S3_SECRET_ACCESS_KEY=<secret-key>
S3_BUCKET_NAME=qms-evidence
S3_REGION_NAME=us-east-1
```

---

## Backups & Integrity

QMS Engine stores file **metadata and SHA-256 checksums** in PostgreSQL and **binary files** in your configured storage backend.

- A PostgreSQL-only backup is **incomplete** — always back up your storage backend (`media/`, S3 bucket, or `minio_data`) on the same schedule as PostgreSQL.
- Periodically test restoration of **both** the database and object storage together.
- Verify your bucket is set to **private** (no anonymous public read access); QMS Engine mediates downloads and logs access via `EvidenceAccessLog`.
