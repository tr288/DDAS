# 🛡️ DDAS — Data Download Duplication Alert System

> An institutional platform that **detects, prevents, and logs duplicate dataset downloads** across departments, saving bandwidth and storage using SHA-256 exact matching and SimHash near-duplicate fingerprinting.

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Tech Stack](#tech-stack)
3. [Architecture Diagram](#architecture-diagram)
4. [Database Schema (ERD)](#database-schema-erd)
5. [User Flow Diagram](#user-flow-diagram)
6. [Admin Flow Diagram](#admin-flow-diagram)
7. [Data Flow Diagram](#data-flow-diagram)
8. [API Endpoint Map](#api-endpoint-map)
9. [Frontend Route Map](#frontend-route-map)
10. [Wireframes](#wireframes)
11. [How to Start the Project](#how-to-start-the-project)
12. [Default User & Admin Credentials](#default-user--admin-credentials)
13. [Bugs Fixed](#bugs-fixed)
14. [Project Structure](#project-structure)
15. [Environment Variables Reference](#environment-variables-reference)
16. [Duplicate Detection Algorithm](#duplicate-detection-algorithm)

---

## Project Overview

DDAS is a **full-stack web application** for Indian academic/research institutions. It provides:

- **Dataset catalogue** — browse, search, and filter research datasets
- **Duplicate detection** — SHA-256 (exact) + SimHash (near-duplicate) before any download
- **Alert system** — real-time WebSocket alerts + persistent alert history
- **Admin control panel** — user management, download activity, dataset management
- **File upload engine** — check-before-upload flow with tamper-proof receipts

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React 19, React Router 7, Vite 8, Vanilla CSS |
| **Backend** | FastAPI 0.115, Python 3.12+, Uvicorn |
| **Database** | SQLite (default `ddas.db`) via aiosqlite + SQLAlchemy 2 async |
| **Real-time** | WebSocket (`/api/v1/ws/alerts`) via FastAPI |
| **Hashing** | SHA-256 (exact match) + Blake2b SimHash 64-bit (near-duplicate) |
| **Auth** | Token-based (simple opaque token stored in `localStorage`) |
| **Testing** | pytest + pytest-asyncio + httpx |

---

## Architecture Diagram

```mermaid
graph TB
    subgraph Browser["Browser (React SPA)"]
        UI[UI Components]
        CTX[Context Layer<br/>AuthContext / ThemeContext]
        SVC[API Service Layer<br/>services/api.js]
        WS[WebSocket Client<br/>ws://localhost:8000/api/v1/ws/alerts]
    end

    subgraph Backend["FastAPI Backend (Python)"]
        MW[CORS Middleware]
        subgraph Routers["Routers"]
            AUTH[/api/auth]
            DS[/api/datasets]
            DL[/api/downloads]
            ALT[/api/alerts]
            DASH[/api/dashboard]
            ADM[/api/admin]
            V1[/api/v1 Core Engine]
        end
        subgraph Services["Services"]
            FP[fingerprints.py SHA-256 plus SimHash]
            HUB[AlertHub WebSocket Broadcaster]
        end
    end

    subgraph Storage["Persistence"]
        DB[(SQLite ddas.db)]
        FS[File Storage ./storage/]
    end

    UI --> CTX --> SVC
    SVC -- HTTP REST --> MW --> Routers
    WS -- WebSocket --> HUB
    Routers --> Services
    Routers --> DB
    V1 --> FS
    HUB --> WS
```

---

## Database Schema (ERD)

```mermaid
erDiagram
    USER {
        string id PK
        string full_name
        string email UK
        string password_hash
        string department
        string role
        string joined_date
    }

    DATASET {
        string id PK
        string slug UK
        string name
        text description
        string size
        bigint size_bytes
        string format
        string time_period
        string spatial_domain
        string source
        string availability
        string checksum
        string category
        text tags_json
        text existing_copy_json
    }

    DOWNLOAD_RECORD {
        string id PK
        string dataset_id FK
        string dataset_slug
        string dataset_name
        string size
        string format
        string downloaded_at
        string user_email
        string status
        string duplicate_prevention_status
    }

    APP_ALERT {
        string id PK
        string dataset_id
        string dataset_slug
        string dataset_name
        string alert_type
        string similarity_score
        string timestamp
        string requesting_user
        string requesting_user_email
        string requesting_dept
        string existing_user
        string existing_location
        string status
        string size
    }

    FILE_RECORD {
        uuid id PK
        string sha256 UK
        string fuzzy_hash
        string filename
        string content_type
        bigint size_bytes
        string uploader_id
        string department
        string storage_key UK
        datetime created_at
    }

    CHECK_RECEIPT {
        uuid id PK
        string uploader_id
        string filename
        string sha256
        string fuzzy_hash
        bigint size_bytes
        uuid matched_file_id FK
        string match_kind
        int similarity_score
        datetime expires_at
        bool consumed
    }

    ACTIVITY_LOG {
        uuid id PK
        uuid file_id FK
        string uploader_id
        string department
        string filename
        bigint size_bytes
        string action
        bool exact_match
        int similarity_score
        datetime created_at
    }

    DUPLICATE_ALERT {
        uuid id PK
        uuid activity_id FK
        uuid matched_file_id FK
        int similarity_score
        string resolved_action
        text override_reason
        datetime created_at
    }

    DATASET ||--o{ DOWNLOAD_RECORD : "downloaded as"
    FILE_RECORD ||--o{ CHECK_RECEIPT : "verified via"
    FILE_RECORD ||--o{ ACTIVITY_LOG : "logged in"
    FILE_RECORD ||--o{ DUPLICATE_ALERT : "matched in"
    ACTIVITY_LOG ||--o{ DUPLICATE_ALERT : "triggers"
```

---

## User Flow Diagram

```mermaid
flowchart TD
    A([User visits site]) --> B{Authenticated?}
    B -- No --> C[Login page]
    C --> D[Enter email plus password]
    D --> E{Backend /api/auth/login}
    E -- Invalid --> F[Show error]
    F --> D
    E -- Valid USER --> G[Store token plus user in localStorage]
    G --> H[Dashboard]

    H --> I{User Action}
    I --> J[Browse /datasets]
    I --> K[View /downloads]
    I --> L[View /alerts]
    I --> M[View /profile]

    J --> N[Search and Filter datasets]
    N --> O[Click dataset]
    O --> P[DatasetDetails page]
    P --> Q{Click Download}
    Q --> R[POST /api/downloads/check]
    R --> S{Duplicate found?}

    S -- No duplicate --> T[Show Clean Download dialog]
    T --> U[Confirm POST /api/downloads]
    U --> V[Download Recorded]

    S -- Duplicate found --> W[Show Duplicate Warning modal]
    W --> X{User choice}
    X -- Cancel --> P
    X -- Download Anyway --> Y[POST /api/downloads status=Downloaded anyway]
    Y --> Z[Alert created in DB]
    Z --> V

    K --> AA[GET /api/downloads?userEmail=...]
    L --> BB[GET /api/alerts/my?userEmail=...]
```

---

## Admin Flow Diagram

```mermaid
flowchart TD
    A([Admin visits site]) --> B{Authenticated?}
    B -- No --> C[Login page]
    C --> D[Enter admin@ddas.in plus password]
    D --> E{Backend validates role=ADMIN}
    E -- Valid ADMIN --> F[Redirect to /admin/dashboard]

    F --> G{Admin Panel Navigation}
    G --> H[/admin/dashboard Stats Overview]
    G --> I[/admin/datasets Manage Datasets]
    G --> J[/admin/users Manage Users]
    G --> K[/admin/activity Download Activity]
    G --> L[/admin/alerts System Alerts]

    H --> M[GET /api/admin/stats]
    I --> N[GET /api/datasets]
    I --> O[POST /api/datasets Create]
    J --> P[GET /api/admin/users]
    K --> Q[GET /api/admin/activity]
    L --> R[GET /api/alerts/system]

    subgraph FileEngine["Core File Engine"]
        FU1[POST /api/v1/check-upload SHA-256 plus SimHash]
        FU2{Duplicate?}
        FU3[POST /api/v1/upload Store unique file]
        FU4[POST /api/v1/duplicate-overrides Override with reason]
        FU5[WS /api/v1/ws/alerts Real-time broadcast]
        FU1 --> FU2
        FU2 -- Unique --> FU3
        FU2 -- Duplicate --> FU4
        FU3 --> FU5
        FU4 --> FU5
    end
```

---

## Data Flow Diagram

```mermaid
sequenceDiagram
    participant U as User Browser
    participant F as React Frontend
    participant B as FastAPI Backend
    participant DB as SQLite DB
    participant HUB as AlertHub WebSocket

    Note over U,HUB: Download Flow
    U->>F: Click Download on dataset page
    F->>B: POST /api/downloads/check
    B->>DB: SELECT dataset WHERE id=?
    DB-->>B: Dataset row with existing_copy_json
    B-->>F: isDuplicate true/false similarityScore duplicateDetails

    alt No Duplicate
        F->>U: Show Clean Download confirmation
        U->>F: Confirm download
        F->>B: POST /api/downloads status=Downloaded
        B->>DB: INSERT DownloadRecord
        B->>DB: UPDATE Dataset existing_copy_json
        DB-->>B: OK
        B-->>F: success=true download record
        F->>U: Download recorded
    else Duplicate Detected
        F->>U: Show Duplicate Warning modal
        U->>F: Download Anyway
        F->>B: POST /api/downloads status=Downloaded anyway
        B->>DB: INSERT DownloadRecord
        B->>DB: INSERT AppAlert
        DB-->>B: OK
        B-->>F: success=true
        F->>U: Download recorded with alert
    end

    Note over U,HUB: Real-time Alert Flow via File Upload Engine
    U->>F: Upload file via /api/v1/check-upload
    F->>B: POST /api/v1/check-upload multipart
    B->>B: Compute SHA-256 plus SimHash
    B->>DB: SELECT FileRecord WHERE sha256=?
    DB-->>B: Match result
    B->>DB: INSERT CheckReceipt ActivityLog DuplicateAlert
    B->>HUB: publish duplicate_detected event
    HUB-->>F: WebSocket push UI notification
    B-->>F: receipt_id status duplicate or unique
```

---

## API Endpoint Map

### Authentication — `/api/auth`
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/auth/login` | Authenticate user, return opaque token |
| `POST` | `/api/auth/signup` | Register new user (role = USER) |

### Datasets — `/api/datasets`
| Method | Path | Description |
|---|---|---|
| `GET` | `/api/datasets` | List all datasets (filter: `search`, `category`, `availability`) |
| `GET` | `/api/datasets/{identifier}` | Get dataset by ID or slug |
| `POST` | `/api/datasets` | Create new dataset |

### Downloads — `/api/downloads`
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/downloads/check` | Check for duplicate before downloading |
| `POST` | `/api/downloads` | Record a confirmed download |
| `GET` | `/api/downloads` | List downloads (filter: `userEmail`) |

### Alerts — `/api/alerts`
| Method | Path | Description |
|---|---|---|
| `GET` | `/api/alerts/my` | Get alerts for a specific user |
| `GET` | `/api/alerts/system` | Get all system-wide alerts (admin) |

### Dashboard — `/api/dashboard`
| Method | Path | Description |
|---|---|---|
| `GET` | `/api/dashboard/user-stats` | User-specific stats (downloads, saved GB) |

### Admin — `/api/admin`
| Method | Path | Description |
|---|---|---|
| `GET` | `/api/admin/stats` | Platform-wide statistics |
| `GET` | `/api/admin/users` | All registered users |
| `GET` | `/api/admin/activity` | All downloads + all alerts |

### Core File Engine — `/api/v1`
| Method | Path | Description |
|---|---|---|
| `POST` | `/api/v1/check-upload` | SHA-256 + SimHash duplicate check, issues receipt |
| `POST` | `/api/v1/upload` | Store unique file (requires valid receipt) |
| `POST` | `/api/v1/duplicate-overrides` | Log override with reason |
| `GET` | `/api/v1/dashboard-stats` | File-level statistics |
| `GET` | `/api/v1/recent-activity` | Recent activity log |
| `WS` | `/api/v1/ws/alerts` | Real-time duplicate alert WebSocket |

### Operational
| Method | Path | Description |
|---|---|---|
| `GET` | `/healthz` | Health check |
| `GET` | `/api/test` | Backend connectivity check |

---

## Frontend Route Map

```
/                   → RootRedirect (→ /login or /dashboard or /admin/dashboard)
/login              → Login page (public)
/signup             → Signup page (public)

── Authenticated User Routes ────────────────────────────────────────────
/dashboard          → User Dashboard (stats, quick links)
/datasets           → Dataset Catalogue (search, filter)
/datasets/:slug     → Dataset Details + Download flow
/downloads          → My Downloads history
/alerts             → My Alerts (duplicate warnings)
/profile            → User Profile

── Admin-Only Routes ────────────────────────────────────────────────────
/admin/dashboard    → Admin Dashboard (platform stats)
/admin/datasets     → Manage Datasets (create, view all)
/admin/users        → Manage Users (view all registrations)
/admin/activity     → Download Activity (all records)
/admin/alerts       → System Alerts (all duplicate events)
```

**Route Guards:**
- `ProtectedRoute` — redirects unauthenticated users to `/login`
- `AdminRoute` — redirects non-admin users to `/dashboard`
- `RootRedirect` — smart redirect based on auth state and role

---

## Wireframes

### Login Page
```
┌─────────────────────────────────────────────────────┐
│  DDAS  Data Download Duplication Alert System        │
├─────────────────────────────────────────────────────┤
│                                                     │
│          ┌──────────────────────────────┐           │
│          │      Sign in to DDAS         │           │
│          ├──────────────────────────────┤           │
│          │  Institutional Email          │           │
│          │  [________________________]  │           │
│          │                              │           │
│          │  Password                    │           │
│          │  [________________________]  │           │
│          │                              │           │
│          │  [       Sign In          ]  │           │
│          │                              │           │
│          │  Don't have an account?      │           │
│          │  [ Create Account ]          │           │
│          └──────────────────────────────┘           │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### User Dashboard
```
┌────────────────────────────────────────────────────────────────┐
│  DDAS         [Datasets] [Downloads] [Alerts]      User Menu  │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  Welcome back, Institutional Researcher                        │
│                                                                │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────┐ │
│  │  Datasets    │ │  Downloads   │ │  Prevented   │ │Saved │ │
│  │     15       │ │      8       │ │      3       │ │57.3GB│ │
│  └──────────────┘ └──────────────┘ └──────────────┘ └──────┘ │
│                                                                │
│  Quick Actions                                                 │
│  [ Browse Datasets ] [ View Downloads ] [ View Alerts ]       │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

### Dataset Catalogue
```
┌────────────────────────────────────────────────────────────────┐
│  DDAS         [Datasets] [Downloads] [Alerts]      User Menu  │
├────────────────────────────────────────────────────────────────┤
│  Research Dataset Catalogue                                    │
│  [Search datasets...      ] [Category v] [Availability v]     │
├────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────┐  │
│  │ Indian Meteorological Rainfall & Surface Temperature     │  │
│  │ Climate Science  |  CSV/NetCDF  |  12.4 GB              │  │
│  │ Spatial: All-India  |  Period: 2000-2025                │  │
│  │ Availability: Institutional Node      [View Details ->] │  │
│  └─────────────────────────────────────────────────────────┘  │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │ National Urban Air Quality Index (PM2.5 PM10 NOx)       │  │
│  │ Environmental Science  |  CSV  |  3.8 GB                │  │
│  │ Spatial: 132 Indian Cities  |  Period: 2015-2025        │  │
│  │ WARNING: Duplicate Copy Exists    [View Details ->]     │  │
│  └─────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────┘
```

### Dataset Details + Download Flow
```
┌────────────────────────────────────────────────────────────────┐
│  <- Back to Datasets                                          │
│  Indian Meteorological Rainfall & Surface Temperature         │
├────────────────────────────────────────────────────────────────┤
│  Description: 25-year historical weather dataset from IMD...  │
│                                                                │
│  Size: 12.4 GB  |  Format: CSV/NetCDF  |  Category: Climate  │
│  Source: IMD    |  Period: 2000-2025    |  Domain: All-India   │
│  Checksum: ab12cd34ef56...                                     │
│  Tags: [weather] [rainfall] [temperature] [IMD]               │
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  No duplicate found in institute repository              │ │
│  │  Status: Clean — Safe to download                       │ │
│  │                      [ Download Dataset ]               │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  -- Duplicate Modal (when duplicate is detected) ----------   │
│  |  WARNING: Duplicate Copy Detected! (99.4% similarity)  |   │
│  |  Already downloaded by: Dr. Priya Sharma               |   │
│  |  Location: Lab Storage Node (NAS)                      |   │
│  |  Date: 2026-03-12                                      |   │
│  |  [ Cancel ]              [ Download Anyway ]           |   │
│  -----------------------------------------------------------   │
└────────────────────────────────────────────────────────────────┘
```

### Admin Dashboard
```
┌────────────────────────────────────────────────────────────────┐
│  DDAS Admin Panel                               Admin Menu    │
├──────────────────┬─────────────────────────────────────────────┤
│  Navigation      │  Platform Overview                         │
│  ─────────────── │  ─────────────────────────────────────     │
│  Dashboard       │  ┌────────┐ ┌──────┐ ┌──────┐ ┌──────┐   │
│  Datasets        │  │Datasets│ │Users │ │DLs   │ │Saved │   │
│  Users           │  │  15    │ │  5   │ │  42  │ │342GB │   │
│  Activity        │  └────────┘ └──────┘ └──────┘ └──────┘   │
│  Alerts          │                                            │
│                  │  Recent Downloads       Recent Alerts      │
│                  │  ──────────────────     ──────────────     │
│                  │  user@ddas.in           ALERT: Overlap     │
│                  │  Climate Dataset        99.4% similarity   │
│                  │  2026-08-14             2026-08-14         │
└──────────────────┴─────────────────────────────────────────────┘
```

---

## How to Start the Project

### Prerequisites

| Tool | Minimum Version |
|---|---|
| Python | 3.11+ |
| Node.js | 18+ |
| npm | 9+ |

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd DDAS_FINALL
```

### 2. Backend Setup

```bash
# Navigate to backend
cd backend

# Create a Python virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### Configure Environment (Optional)

The project uses **SQLite by default** — no database server is needed.

The database file `ddas.db` is stored at `backend/ddas.db` and is auto-created.

To override settings, create `backend/app/.env`:

```env
DATABASE_URL=sqlite+aiosqlite:///./ddas.db
CORS_ORIGINS=http://localhost:5173
LOG_LEVEL=INFO
MAX_UPLOAD_BYTES=1073741824
CHECK_TTL_SECONDS=900
NEAR_DUPLICATE_THRESHOLD=88
```

#### Seed the Database

```bash
# From the backend/ directory (with venv active)
python seed.py
```

This inserts **15 research datasets** and **5 default users** into the database.

To reset the database completely:

```bash
python seed.py --reset
```

#### Start the Backend Server

```bash
# From the backend/ directory
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API: `http://localhost:8000`
- Interactive Docs (Swagger): `http://localhost:8000/docs`
- Health check: `http://localhost:8000/healthz`

---

### 3. Frontend Setup

```bash
# Open a new terminal, navigate to frontend
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

App: `http://localhost:5173`

---

### 4. Quick-Start (Both Servers)

**Terminal 1 — Backend:**
```bash
cd backend
venv\Scripts\activate
python seed.py          # First time only
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

Open `http://localhost:5173` in your browser.

---

### 5. Running Tests

```bash
cd backend
pytest tests/ -v
```

---

## Default User & Admin Credentials

These accounts are seeded by `python seed.py`:

### Admin Account

| Field | Value |
|---|---|
| **Email** | `admin@ddas.in` |
| **Password** | `Admin@12345` |
| **Role** | `ADMIN` |
| **Name** | System Administrator |
| **Department** | Central IT & Data Infrastructure |
| **Access** | Full admin panel at `/admin/dashboard` |

### Regular User Accounts

| Name | Email | Password | Department |
|---|---|---|---|
| Institutional Researcher | `user@ddas.in` | `User@12345` | Computer Science & Engineering |
| Dr. Aris Thorne | `researcher2@ddas.in` | `Research@12345` | Civil & Environmental Engineering |
| Prof. Priya Sharma | `priya.sharma@ddas.in` | `Priya@12345` | Bioinformatics & Genomics |
| Dr. Rajesh Verma | `rajesh.verma@ddas.in` | `Rajesh@12345` | Electrical & Quantum Engineering |

> **Note:** All new signups via `/signup` automatically receive the `USER` role.

> **Warning:** Change these credentials before any production deployment.

---

## Bugs Fixed

### Bug 1 — SQLAlchemy `or_()` with Python Boolean (Critical)

**File:** `backend/app/routers/alerts.py`

The `get_my_alerts` endpoint had a Python boolean expression inside SQLAlchemy's `or_()`:

```python
# BEFORE (buggy)
stmt = stmt.where(
    or_(
        AppAlert.requesting_user_email.ilike(userEmail.strip()),
        AppAlert.requesting_user_email == None,
        userEmail.lower() == "user@ddas.in",   # Python bool — NOT SQL!
    )
)
```

`userEmail.lower() == "user@ddas.in"` is a Python boolean, not a SQL expression. SQLAlchemy can treat a Python `True` as a valid SQL clause, meaning regular users could potentially see all alerts, and the super-user logic was unreliable.

```python
# AFTER (fixed)
if userEmail.strip().lower() != "user@ddas.in":
    stmt = stmt.where(
        AppAlert.requesting_user_email.ilike(userEmail.strip())
    )
# else: no WHERE clause -> super-user sees all alerts
```

---

## Project Structure

```
DDAS_FINALL/
|-- backend/
|   |-- app/
|   |   |-- __init__.py
|   |   |-- main.py          <- FastAPI app, middleware, router includes
|   |   |-- config.py        <- Settings via pydantic-settings
|   |   |-- database.py      <- Async SQLite engine + session factory
|   |   |-- models.py        <- SQLAlchemy ORM models (7 tables)
|   |   |-- schemas.py       <- Pydantic request/response schemas
|   |   |-- routers/
|   |   |   |-- auth.py      <- /api/auth (login, signup)
|   |   |   |-- datasets.py  <- /api/datasets (CRUD)
|   |   |   |-- downloads.py <- /api/downloads (check + record)
|   |   |   |-- alerts.py    <- /api/alerts (my + system) [FIXED]
|   |   |   |-- dashboard.py <- /api/dashboard (user-stats)
|   |   |   |-- admin.py     <- /api/admin (stats, users, activity)
|   |   |   `-- api.py       <- /api/v1 (file engine)
|   |   `-- services/
|   |       |-- fingerprints.py  <- SHA-256 + SimHash (Blake2b)
|   |       `-- alerts.py        <- WebSocket AlertHub broadcaster
|   |-- tests/               <- pytest test suite
|   |-- storage/             <- Uploaded files (sha256-addressed)
|   |-- ddas.db              <- SQLite database (auto-created)
|   |-- seed.py              <- Database seeder (15 datasets + 5 users)
|   `-- requirements.txt     <- Python dependencies
|
`-- frontend/
    |-- src/
    |   |-- main.jsx         <- React entry point
    |   |-- App.jsx          <- Root component (providers + layout)
    |   |-- routes/
    |   |   `-- AppRoutes.jsx  <- All routes + guards
    |   |-- context/
    |   |   |-- AuthContext.jsx  <- Auth state (login, signup, logout)
    |   |   `-- ThemeContext.jsx <- Light/dark theme
    |   |-- services/
    |   |   `-- api.js       <- All API calls (fetch, with mock fallback)
    |   |-- pages/
    |   |   |-- auth/        -> Login.jsx, Signup.jsx
    |   |   |-- dashboard/   -> Dashboard.jsx
    |   |   |-- datasets/    -> Datasets.jsx, DatasetDetails.jsx,
    |   |   |                    MyDownloads.jsx, Alerts.jsx
    |   |   |-- user/        -> Profile.jsx
    |   |   `-- admin/       -> AdminDashboard.jsx, ManageDatasets.jsx,
    |   |                        ManageUsers.jsx, DownloadActivity.jsx,
    |   |                        AdminAlerts.jsx
    |   |-- components/
    |   |   |-- common/      -> Header, Footer, Navbar, Sidebar
    |   |   |-- auth/        -> Auth form components
    |   |   `-- datasets/    -> Dataset card/list components
    |   |-- data/            -> mockData.js (fallback when backend is off)
    |   `-- styles/          -> global.css
    |-- index.html
    |-- vite.config.js
    `-- package.json
```

---

## Environment Variables Reference

### Backend (`backend/app/.env`)

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite+aiosqlite:///./ddas.db` | DB connection string |
| `STORAGE_ROOT` | `./storage` | File upload storage directory |
| `MAX_UPLOAD_BYTES` | `1073741824` (1 GB) | Max file upload size |
| `CHECK_TTL_SECONDS` | `900` (15 min) | Validity of a check receipt |
| `NEAR_DUPLICATE_THRESHOLD` | `88` | SimHash similarity % to flag near-duplicate |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated allowed origins |
| `LOG_LEVEL` | `INFO` | Uvicorn log level |

### Frontend (optional `frontend/.env`)

| Variable | Default | Description |
|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000/api` | Backend API base URL |

---

## Duplicate Detection Algorithm

DDAS uses a two-stage fingerprinting pipeline:

### Stage 1 — Exact Match (SHA-256)
- Computes SHA-256 of the entire file
- If any `FileRecord` has the same hash → **100% exact duplicate**

### Stage 2 — Near-Duplicate (SimHash / Blake2b)
- Reads file in 64 KB chunks
- Each chunk → 64-bit hash via `blake2b(digest_size=8)`
- Builds a 64-bit SimHash vector (bit voting across all chunks)
- Compares Hamming distance with all existing files in a ±25% size window
- Similarity = `(64 - hamming_distance) / 64 × 100`
- If similarity >= `NEAR_DUPLICATE_THRESHOLD` (default 88%) → **near-duplicate**

### Receipt-Based Upload Flow
```
1. POST /api/v1/check-upload   -> receive receipt_id (TTL: 15 min)
2. If unique  -> POST /api/v1/upload (with receipt_id)
3. If duplicate -> POST /api/v1/duplicate-overrides (with reason)
```

Receipts prevent Time-of-Check/Time-of-Use (TOCTOU) race conditions in concurrent upload scenarios.

---

*DDAS v1.0.0 — Generated documentation*
