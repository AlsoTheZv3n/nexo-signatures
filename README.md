# NEXO Signatures

Central email signature management for Microsoft 365 — built for Swiss SMBs.

NEXO Signatures is a self-hosted SaaS platform (CodeTwo alternative) that lets managed service providers (MSPs) centrally manage email signatures across multiple Microsoft 365 tenants. Signatures are applied server-side via SMTP relay, client-side via Outlook Add-in, or both.

---

## Architecture

```
nexo-signatures/
├── packages/
│   ├── backend/          # Python · FastAPI · SQLAlchemy · Jinja2
│   ├── smtp-relay/       # Python · aiosmtpd · MIME injection
│   ├── admin-ui/         # React · TypeScript · Vite · Tailwind
│   ├── user-portal/      # React · TypeScript · Vite · Tailwind
│   └── outlook-addin/    # TypeScript · Office.js · MSAL · Webpack
├── infra/
│   ├── docker-compose.yml
│   ├── docker-compose.prod.yml
│   └── nginx/
├── .github/workflows/    # CI/CD (GitHub Actions)
├── turbo.json
└── pnpm-workspace.yaml
```

### How it works

```
┌─────────────┐    ┌──────────────┐    ┌─────────────────┐
│  Outlook    │    │  Exchange    │    │  NEXO SMTP      │
│  Add-in     │───▶│  Online      │───▶│  Relay          │
│  (client)   │    │  (transport  │    │  (server-side   │
│             │    │   rule)      │    │   injection)    │
└──────┬──────┘    └──────────────┘    └────────┬────────┘
       │                                        │
       │         ┌──────────────┐               │
       └────────▶│  NEXO API    │◀──────────────┘
                 │  (FastAPI)   │
                 └──────┬───────┘
                        │
              ┌─────────┴──────────┐
              │                    │
        ┌─────┴─────┐      ┌──────┴──────┐
        │ Admin UI  │      │ User Portal │
        │ (React)   │      │ (React)     │
        └───────────┘      └─────────────┘
```

**Three signature modes:**
- **Cloud** — Server-side injection via SMTP relay. Works with any mail client.
- **Outlook** — Client-side via Office.js Add-in with event-based activation.
- **Combo** — Both. Outlook Add-in takes priority, SMTP relay as fallback.

---

## Features

- **Multi-Tenant (MSP)** — Manage signatures for multiple M365 tenants from one panel
- **Rule Engine** — Priority-based rules with sender/recipient scope, keywords, scheduling
- **Template Renderer** — Jinja2 templates with `{{placeholders}}`, conditional blocks, CSS inlining
- **SMTP Relay** — aiosmtpd-based relay with MIME injection, anti-loop protection, TLS
- **Outlook Add-in** — Event-based activation (`OnNewMessageCompose`, `OnMessageRecipientsChanged`)
- **Entra ID Sync** — Automatic user attribute sync from Microsoft Graph API (every 20 min)
- **User Self-Service** — End users can edit allowed fields via the User Portal
- **CSV Import/Export** — Bulk attribute management
- **Custom Attributes** — Define custom fields (`{{custom_linkedinUrl}}`) per tenant
- **License Management** — Plan-based feature gating (Starter / Business / Enterprise)
- **Audit Log** — Track all admin actions
- **Notifications** — Email alerts for token expiry, connector errors, license warnings

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12 · FastAPI · SQLAlchemy (async) · Pydantic v2 |
| Database | PostgreSQL 16 (production) · SQLite (development) |
| SMTP Relay | Python · aiosmtpd · aiosmtplib |
| Admin UI | React 18 · TypeScript · Vite · Tailwind CSS · TanStack Query · Zustand |
| User Portal | React 18 · TypeScript · Vite · Tailwind CSS |
| Outlook Add-in | TypeScript · Office.js · MSAL Browser · Webpack |
| Auth | JWT · MSAL · Microsoft Entra ID |
| Template Engine | Jinja2 · premailer (CSS inlining) |
| Scheduler | APScheduler |
| CI/CD | GitHub Actions |
| Infrastructure | Docker · nginx · Railway |

---

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL 16 (or use SQLite for development)

### 1. Clone and install

```bash
git clone https://github.com/your-org/nexo-signatures.git
cd nexo-signatures
```

### 2. Backend

```bash
cd packages/backend
cp .env.example .env        # Edit with your values
pip install -e ".[dev]"
```

For local development with SQLite (no PostgreSQL needed):
```bash
# In .env, set:
DATABASE_URL=sqlite+aiosqlite:///./nexo_dev.db
```

Start the backend:
```bash
uvicorn app.main:app --reload --port 8000
```

Seed demo data (optional):
```bash
python seed_demo.py
```

### 3. Admin UI

```bash
cd packages/admin-ui
npm install
npm run dev                 # http://localhost:3000
```

### 4. User Portal

```bash
cd packages/user-portal
npm install
npm run dev                 # http://localhost:3001
```

### 5. SMTP Relay (optional, for cloud mode)

```bash
cd packages/smtp-relay
pip install -r requirements.txt
python -m src.server
```

### Docker Compose (all services)

```bash
docker compose up --build
```

---

## Environment Variables

### Backend (`packages/backend/.env`)

| Variable | Description | Required |
|---|---|---|
| `DATABASE_URL` | PostgreSQL or SQLite connection string | Yes |
| `SECRET_KEY` | JWT signing key (use a strong random value) | Yes |
| `AZURE_CLIENT_ID` | Azure App Registration client ID | For Entra ID |
| `AZURE_CLIENT_SECRET` | Azure App Registration secret | For Entra ID |
| `AZURE_TENANT_ID` | Azure tenant ID | For Entra ID |
| `NEXO_SMTP_DOMAIN` | Base domain for SMTP relay (default: `smtp.nexo.ch`) | For cloud mode |
| `DEBUG` | Enable debug logging (`true`/`false`) | No |

### SMTP Relay (`packages/smtp-relay/.env`)

| Variable | Description | Required |
|---|---|---|
| `BACKEND_URL` | Backend API URL | Yes |
| `TLS_CERT_PATH` | Path to TLS certificate | For TLS |
| `TLS_KEY_PATH` | Path to TLS private key | For TLS |
| `SMTP_PORT` | SMTP listen port (default: 587) | No |
| `EXCHANGE_SMART_HOST` | Exchange Online SMTP host | Yes |

---

## API Overview

The backend exposes 29 endpoints across these groups:

| Group | Endpoints | Description |
|---|---|---|
| Auth | `POST /auth/token`, `/auth/tenant` | JWT issuance, OAuth consent |
| Tenants | CRUD + `/onboard`, `/status` | Multi-tenant management |
| Signatures | CRUD + `/preview` | Template management |
| Rules | CRUD + `/test` | Rule engine configuration |
| Attributes | CRUD + `/sync`, `/import`, `/export`, `/custom` | User attribute management |
| Licenses | `GET`, `PUT`, `/usage` | License management |
| Add-in | `GET /addin/signature` | Low-latency endpoint for Outlook |
| Self-Service | `GET /me`, `PUT /me`, `/me/signatures` | User Portal API |
| Audit | `GET /audit` | Audit log |
| Internal | `/internal/tenant`, `/internal/signature` | SMTP relay endpoints |

Full interactive docs: `http://localhost:8000/docs`

---

## Testing

### Backend unit tests
```bash
cd packages/backend
pip install -e ".[dev]"
pytest tests/ -v
```

### SMTP Relay tests
```bash
cd packages/smtp-relay
pip install -r requirements.txt pytest
pytest tests/ -v
```

### Frontend type-check
```bash
cd packages/admin-ui && npx tsc --noEmit
cd packages/user-portal && npx tsc --noEmit
```

---

## Project Structure

### Backend (`packages/backend/`)

```
app/
├── api/v1/            # FastAPI route handlers
│   ├── auth.py        # Authentication endpoints
│   ├── tenants.py     # Tenant CRUD
│   ├── signatures.py  # Signature CRUD
│   ├── rules.py       # Rule CRUD
│   ├── attributes.py  # User attributes + CSV + custom attrs
│   ├── licenses.py    # License management
│   ├── addin.py       # Outlook Add-in endpoint
│   ├── me.py          # User self-service
│   ├── audit.py       # Audit log
│   └── internal.py    # SMTP relay internal endpoints
├── core/
│   ├── config.py      # Pydantic Settings
│   ├── security.py    # JWT creation/validation
│   ├── deps.py        # FastAPI dependencies
│   ├── tenant_context.py  # Multi-tenant middleware
│   ├── rate_limit.py  # Rate limiting middleware
│   └── license_guard.py   # License enforcement
├── db/
│   ├── database.py    # Async engine + session
│   ├── base.py        # SQLAlchemy Base
│   ├── types.py       # Portable types (PostgreSQL + SQLite)
│   └── migrations/    # Alembic
├── models/            # SQLAlchemy models (7 tables)
├── schemas/           # Pydantic request/response schemas
└── services/
    ├── rule_engine.py       # Rule evaluation logic
    ├── template_renderer.py # Jinja2 + premailer rendering
    ├── graph_sync.py        # Microsoft Graph API sync
    ├── onboarding.py        # Exchange connector setup
    ├── scheduler.py         # APScheduler jobs
    ├── token_store.py       # Encrypted OAuth storage
    ├── notifications.py     # Email notification service
    └── audit.py             # Audit logging
```

### SMTP Relay (`packages/smtp-relay/`)

```
src/
├── server.py          # aiosmtpd controller + TLS
├── handler.py         # Main SMTP handler (handle_DATA)
├── injector.py        # MIME signature injection
├── loop_guard.py      # Anti-loop + NDR/calendar skip
├── tenant_router.py   # Subdomain → tenant lookup
└── forwarder.py       # Forward to Exchange with retry
```

---

## Design System

The UI follows the **"Sovereign Intelligence"** design system:

- Dark mode with tonal surface layering
- Space Grotesk for headlines, Inter for body text
- No visible borders — sections defined by background color shifts
- Glassmorphism overlays with backdrop-blur
- HUD-style labels (uppercase, wide tracking)
- Technical grid background pattern

---

## Deployment

### Railway (recommended)

```bash
# Install Railway CLI
npm install -g @railway/cli
railway login

# Deploy
railway up --service backend
railway up --service smtp-relay
railway up --service admin-ui
railway up --service user-portal
```

### Docker Compose (production)

```bash
cd infra
docker compose -f docker-compose.prod.yml up -d
```

### Required DNS Records

| Record | Type | Value |
|---|---|---|
| `app.nexo.ch` | CNAME | → admin-ui service |
| `user.nexo.ch` | CNAME | → user-portal service |
| `api.nexo.ch` | CNAME | → backend service |
| `*.smtp.nexo.ch` | A | → smtp-relay IP |

---

## Security

- JWT authentication on all API endpoints
- Rate limiting (100 req/min per IP)
- Internal endpoints blocked from public access via nginx
- OAuth tokens encrypted at rest (Fernet)
- TLS required for SMTP relay (wildcard cert)
- No mail content stored — only signature HTML templates
- CORS restricted to known origins
- Security headers (HSTS, X-Frame-Options, CSP) via nginx

---

## License

Proprietary — NEXO AI. All rights reserved.
