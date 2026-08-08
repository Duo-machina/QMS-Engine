# Compliance OS — Usage Guide

This guide walks you through deploying, configuring, and using Compliance OS.

---

## Table of Contents

1. [Deployment](#deployment)
2. [Configuration](#configuration)
3. [First-Time Setup](#first-time-setup)
4. [Day-to-Day Operation](#day-to-day-operation)
5. [Maintenance](#maintenance)
6. [Project Structure](#project-structure)

---

## Deployment

### Option A: Docker (Recommended)

The application is containerized using Docker Compose.

```bash
# 1. Start all services (db, redis, web, worker, beat)
docker compose up -d

# 2. Run database migrations
docker compose exec web python manage.py migrate

# 3. Create an administrator account
docker compose exec web python manage.py createsuperuser

# 4. Seed standard compliance frameworks (ISO 27001, SOC 2, GDPR, ISO 9001)
docker compose exec web python manage.py seed_frameworks
```

The web app will be available at `http://localhost:8030`.

### Option B: Local Development

```bash
# 1. Create and activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment (set ENVIRONMENT=development for SQLite)
cp .env.example .env

# 4. Run migrations
python manage.py makemigrations
python manage.py migrate

# 5. Create an administrator account
python manage.py createsuperuser

# 6. Seed frameworks
python manage.py seed_frameworks

# 7. Run the dev server
python manage.py runserver

# 8. (Optional) Run Celery worker for background tasks
celery -A compliance_os worker -l info
```

---

## Configuration

### Environment Variables

The application reads configuration from a `.env` file in the project root.

| Variable | Description | Default |
| :--- | :--- | :--- |
| `ENVIRONMENT` | `production` uses PostgreSQL, `development` uses SQLite | `production` |
| `SECRET_KEY` | Django secret key — **set a strong value in production** | *(required)* |
| `DEBUG` | Set to `False` in production | `True` |
| `ALLOWED_HOSTS` | Comma-separated list of allowed domains | `localhost,127.0.0.1` |
| `DB_NAME` | PostgreSQL database name | `compliance_db` |
| `DB_USER` | PostgreSQL username | `postgres` |
| `DB_PASSWORD` | PostgreSQL password | `postgres` |
| `DB_HOST` | Database host | `db` |
| `DB_PORT` | Database port | `5432` |
| `CELERY_BROKER_URL` | Redis broker URL | `redis://localhost:6379/0` |
| `CELERY_RESULT_BACKEND` | Redis result backend | `redis://localhost:6379/0` |
| `GROQ_API_KEY` | Groq API key — **required for AI features** | *(empty)* |
| `GROQ_MODEL` | Groq model | `llama-3.1-70b-versatile` |
| `HF_API_TOKEN` | Hugging Face token — **required for embeddings** | *(empty)* |
| `HF_EMBEDDING_MODEL` | Embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| `HF_ZERO_SHOT_MODEL` | Zero-shot classification model | `facebook/bart-large-mnli` |
| `AI_REQUEST_TIMEOUT` | AI request timeout (seconds) | `60` |

### Reverse Proxy (Caddy)

For production, run Compliance OS behind a reverse proxy like Caddy.

**Caddyfile Configuration:**

```caddy
trust.example.com {
    reverse_proxy host.docker.internal:8030

    encode gzip zstd

    # Static files serving
    handle_path /static/* {
        root * /app/staticfiles
        file_server
    }

    # Media files serving
    handle_path /media/* {
        root * /app/media
        file_server
    }
}
```

> **Note:** If Caddy runs in a separate Docker project, add `extra_hosts` with `host.docker.internal:host-gateway` to the Caddy compose file.

---

## First-Time Setup

Once the server is running, follow this order of operations:

### 1. Define / Import Frameworks

Add the compliance standards you are tracking.

**Auto-import standard frameworks** (ISO 27001, SOC 2, GDPR, ISO 9001) with all clauses, controls, and evidence requirements:

```bash
docker compose exec web python manage.py seed_frameworks
```

**Or add custom standards manually** in the Django admin under the `Framework` section.

### 2. Upload Evidence

Link documents, policies, logs, or screenshots to the evidence requirements under specific controls to prove compliance.

### 3. Conduct Audits

Create audit cycles to review the uploaded evidence and verify control effectiveness.

---

## Day-to-Day Operation

### Managing Findings & CAPA

- **Findings** — When an audit reveals a gap, create a `Finding` and assign a severity level (Minor, Major, Observation, Opportunity).
- **CAPA (Corrective and Preventive Actions)** — For every critical finding, initiate a `CAPA` plan. Define remediation steps, assign an owner, and track status until closure.

### AI Knowledge Base

- Use the `Knowledge` module to upload policy documents.
- The AI indexes these documents, allowing you to query compliance requirements using natural language.

### AI Assessment

- Create an `Assessment Run` against a framework.
- The AI scores each control (Compliant / Partial / Non-Compliant) and provides rationale and recommendations.

### Policy Generation

- Use the `Policy` module to generate policies, procedures, and work instructions with AI assistance.

### Continuous Monitoring

- Add `Monitoring Sources` (GitHub, GitLab, AWS, Azure, etc.).
- Define `Monitoring Rules` mapped to controls.
- Detected issues become `Monitoring Events` and can auto-create findings.

### Workflow Automation

- Create `Workflow Rules` with triggers (evidence expired, audit due, CAPA overdue, etc.).
- Attach `Workflow Actions` (notify, create audit, create finding, create CAPA, etc.).

---

## Maintenance

### Restarting Services

```bash
docker compose restart web
```

### Viewing Logs

**Web application:**
```bash
docker compose logs -f web
```

**Background worker:**
```bash
docker compose logs -f worker
```

**Celery beat:**
```bash
docker compose logs -f beat
```

### Backing Up the Database

```bash
docker compose exec db pg_dump -U postgres compliance_db > backup.sql
```

### Restoring the Database

```bash
cat backup.sql | docker compose exec -T db psql -U postgres compliance_db
```

---

## Project Structure

```
compliance_os/          # Core Django settings and configuration
complianceworkflow/     # Main application logic
├── ai/                 # AI clients and prompt management
├── assessment/         # Compliance assessments
├── audit/              # Audit trail and management
├── capa/               # Corrective and Preventive Actions
├── evidence/           # Evidence collection and storage
├── framework/          # Compliance frameworks (ISO, SOC 2, GDPR, etc.)
├── knowledge/          # AI-powered knowledge base
├── monitoring/         # Continuous monitoring integrations
├── policy/             # Policy generation and management
├── risk/               # Risk management and registers
└── workflow/           # Workflow orchestration
organization/           # Organization, profile, roles, memberships, and users
docker/                 # Docker entrypoint script
templates/              # Django HTML templates
static/                 # Static assets