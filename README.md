# Compliance OS

**Open-source infrastructure for continuous compliance.**

Compliance OS is a self-hosted compliance operating system that helps organizations manage ISO 27001, ISO 9001, SOC 2, GDPR, NDPR, and future frameworks — all in one workspace.

> **One installation. One workspace. Your entire compliance team.**

---

## What is Compliance OS?

Compliance OS is not just another compliance dashboard. It is a **compliance engine** that treats every framework as data. Instead of hardcoding ISO requirements, Compliance OS lets you ingest any compliance framework and assess your organization against it.

Think of it as the **operating system** for your compliance program:

- **Frameworks are data** — ISO 27001, ISO 9001, SOC 2, GDPR, NDPR are simply framework packages loaded into the platform.
- **Controls are structured** — Every clause, control, and evidence requirement is modeled and queryable.
- **Evidence is centralized** — Upload documents, policies, logs, and screenshots, then map them to controls.
- **AI assists** — AI-driven assessment, policy generation, and gap analysis reduce manual effort.
- **Continuous, not annual** — Monitor integrations, automate workflows, and track compliance in real time.

### Who is it for?

| User | What they get |
|---|---|
| **Solo operator** | A single install to track their own compliance |
| **Compliance team** | One workspace with Owner, Admin, Auditor, and Member roles |
| **Consultants** | A tool to run audits and manage client evidence |
| **Startups** | A path to ISO 27001 / SOC 2 without expensive GRC tools |

### Single-workspace by design

Compliance OS is **single-workspace by default** — no SaaS multi-tenancy. One installation serves one organization and its team. This keeps the open-source edition simple to deploy and operate while preserving full collaboration.

```text
Compliance OS
│
├── Organization / Workspace
│   ├── Owner
│   ├── Admin
│   ├── Auditor
│   └── Member
│
├── Framework Engine
├── Control Library
├── Evidence Repository
├── Risk Engine
├── Audit Engine
├── Findings / CAPA
├── Policy Engine
├── AI Assessment Engine
├── Monitoring Engine
├── Workflow Engine
└── Knowledge / RAG
```

---

## Features

- **Framework Engine** — Ingest any compliance framework (ISO 27001, ISO 9001, SOC 2, GDPR, NDPR) as data
- **Control Library** — Clause-by-clause controls with evidence requirements
- **Evidence Repository** — Upload, map, and track evidence against controls
- **Risk Management** — Asset register, risk register, likelihood × impact scoring
- **Audit Management** — Audit programs, checklists, and audit execution
- **Findings & CAPA** — Track findings and corrective/preventive actions
- **Policy Management** — AI-assisted policy, procedure, and work-instruction generation
- **AI Assessment** — AI-driven control scoring and gap analysis
- **Continuous Monitoring** — Integrate GitHub, GitLab, AWS, Azure, and more
- **Workflow Automation** — Trigger-based rules and actions
- **Knowledge / RAG** — Index documents and evidence for AI retrieval
- **Reporting** — Compliance scores, gap analysis, and readiness reports

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 5, Django REST Framework |
| Database | PostgreSQL (SQLite for dev) |
| Task Queue | Celery + Redis |
| AI | Groq, Hugging Face Inference API |
| Storage | Local filesystem / S3-compatible |
| Web Server | Gunicorn + WhiteNoise |

---

## Deployment

Compliance OS can be deployed two ways:

### Option 1: Docker (Recommended for production)

The fastest way to run Compliance OS in production is with Docker Compose.

```bash
# 1. Clone the repository
git clone https://github.com/pluggedspace/trustportal.git
cd trustportal

# 2. Configure environment
cp .env.example .env
# Edit .env and set SECRET_KEY, DEBUG=False, ALLOWED_HOSTS, etc.

# 3. Start the stack
docker-compose up --build
```

This starts:

- `db` — PostgreSQL
- `redis` — Celery broker
- `web` — Django + Gunicorn on port `8030`
- `worker` — Celery worker
- `beat` — Celery beat scheduler

Then create a superuser and seed frameworks:

```bash
docker-compose exec web python manage.py createsuperuser
docker-compose exec web python manage.py seed_frameworks
```

Access the app at `http://localhost:8030` (admin at `/admin/`).

### Option 2: Local Development

For development, you can run Compliance OS directly with Python.

```bash
# 1. Create a virtual environment
python -m venv venv

# 2. Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Set ENVIRONMENT=development to use SQLite

# 5. Run migrations
python manage.py makemigrations
python manage.py migrate

# 6. Create a superuser
python manage.py createsuperuser

# 7. Seed frameworks
python manage.py seed_frameworks

# 8. Run the dev server
python manage.py runserver

# 9. Run Celery (optional)
celery -A compliance_os worker -l info
```

---

## 📖 Full Usage Guide

For detailed instructions on deployment, configuration, maintenance, and day-to-day operation, see the **[Usage Guide](USAGE.md)**.

---

## API Endpoints

### Organization
- `/api/organization/organizations/` — Organization / workspace
- `/api/organization/profiles/` — Organization profile
- `/api/organization/roles/` — User roles
- `/api/organization/memberships/` — User ↔ organization ↔ role memberships
- `/api/organization/users/` — User management

### Framework
- `/api/framework/frameworks/` — Compliance frameworks
- `/api/framework/clauses/` — Framework clauses
- `/api/framework/controls/` — Controls
- `/api/framework/evidence-requirements/` — Evidence requirements

### Evidence
- `/api/evidence/evidence/` — Evidence repository
- `/api/evidence/mappings/` — Evidence to control mappings

### Risk
- `/api/risk/assets/` — Asset register
- `/api/risk/risks/` — Risk register

### Audit
- `/api/audit/programs/` — Audit programs
- `/api/audit/audits/` — Audits

### Findings
- `/api/findings/findings/` — Audit findings

### CAPA
- `/api/capa/capas/` — Corrective and preventive actions

### Knowledge / RAG
- `/api/knowledge/collections/` — Knowledge collections
- `/api/knowledge/documents/` — Indexed source documents
- `/api/knowledge/chunks/` — Searchable document chunks

### AI Assessment
- `/api/assessment/runs/` — Assessment executions
- `/api/assessment/controls/` — Control-by-control AI assessment results
- `/api/assessment/evidence/` — Evidence matches

### Policy
- `/api/policy/templates/` — Policy generation templates
- `/api/policy/documents/` — Generated and managed policy documents

### Monitoring
- `/api/monitoring/sources/` — Continuous monitoring integrations
- `/api/monitoring/rules/` — Monitoring rules
- `/api/monitoring/events/` — Detected monitoring events

### Workflow
- `/api/workflow/rules/` — Workflow triggers and conditions
- `/api/workflow/actions/` — Workflow actions
- `/api/workflow/runs/` — Workflow execution history
- `/api/workflow/action-runs/` — Individual action execution history

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `SECRET_KEY` | Django secret key | *(required)* |
| `DEBUG` | Debug mode | `True` |
| `ALLOWED_HOSTS` | Comma-separated hosts | `localhost,127.0.0.1` |
| `DB_NAME` | PostgreSQL database name | `compliance_db` |
| `DB_USER` | PostgreSQL user | `postgres` |
| `DB_PASSWORD` | PostgreSQL password | `postgres` |
| `DB_HOST` | PostgreSQL host | `db` |
| `DB_PORT` | PostgreSQL port | `5432` |
| `CELERY_BROKER_URL` | Redis broker URL | `redis://localhost:6379/0` |
| `CELERY_RESULT_BACKEND` | Redis result backend | `redis://localhost:6379/0` |
| `GROQ_API_KEY` | Groq API key (AI) | *(optional)* |
| `GROQ_MODEL` | Groq model | `llama-3.1-70b-versatile` |
| `HF_API_TOKEN` | Hugging Face token (embeddings) | *(optional)* |
| `HF_EMBEDDING_MODEL` | Embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| `HF_ZERO_SHOT_MODEL` | Zero-shot classification model | `facebook/bart-large-mnli` |
| `AI_REQUEST_TIMEOUT` | AI request timeout (seconds) | `60` |

---

## License

Compliance OS is open-source software licensed under the [Apache License 2.0](LICENSE).

This leaves you free to build commercial hosted services, enterprise features, managed deployments, integrations, and support around the project.

---

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) to get started.

---

## Security

Found a security issue? Please read [SECURITY.md](SECURITY.md) and report it responsibly.

---

## Roadmap

- [ ] Advanced RAG retrieval strategies
- [ ] Expanded continuous monitoring integrations
- [ ] Frontend dashboard for compliance tracking
- [ ] Marketplace for framework packs
- [ ] Enterprise SSO / SAML
- [ ] Automated evidence collectors

---

## About

Compliance OS is built and maintained by [Pluggedspace](https://pluggedspace.org).