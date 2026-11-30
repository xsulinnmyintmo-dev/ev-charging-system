# EV Car Charging Management System (VoltCharge CMS)

An enterprise-grade EV Charging Management System (EV-CMS) featuring central charge point management (OCPP 1.6-J), real-time charger telemetry, automated session billing, role-based access control (RBAC), and a responsive React SaaS dashboard.

---

## 1. System Architecture

- **Backend**: Python 3.11+, FastAPI (REST + WebSockets), SQLAlchemy 2.0 ORM, Pydantic v2.
- **Frontend**: React 18, Vite, Tailwind CSS, Lucide React, Recharts.
- **Protocol**: OCPP 1.6-J Central System (Central Charge Point Management System - CSMS).
- **Database**: PostgreSQL / SQLite (via SQLAlchemy async engine).
- **Security**: JWT Bearer Tokens (Access + Refresh), Bcrypt password hashing, RBAC.

```
EV Car Char/
├── backend/
│   ├── app/
│   │   ├── core/           # Security, config, dependencies
│   │   ├── database/       # SQLAlchemy engine & session maker
│   │   ├── models/         # 14 normalized database models
│   │   ├── schemas/        # Pydantic input/output validation schemas
│   │   ├── routers/        # Auth, Stations, Customers, Sessions, Analytics, OCPP
│   │   ├── ocpp/           # OCPP 1.6-J handler & hardware simulator
│   │   └── utils/          # Database seeding script
│   ├── migrations/         # Alembic database migration scripts
│   ├── tests/              # Pytest automated test suites
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── context/        # AuthContext (JWT & state management)
│   │   ├── layouts/        # Main enterprise sidebar layout
│   │   ├── pages/          # Dashboard, Stations, Chargers, Sessions, Customers, Payments, Settings, Login
│   │   └── services/       # Centralized API service layer
│   ├── Dockerfile
│   └── nginx.conf
├── docs/                   # Full Architecture, API, Database, and Test Specs
├── docker-compose.yml
├── .env.example
├── start_backend.bat
└── start_frontend.bat
```

---

## 2. Default Seeded Credentials

When running the system with `seed_data.py`, the following demo accounts are available:

| Role | Email | Password | Scope |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin@voltcharge.com` | `admin123` | Full system control: stations, chargers, staff, user management, billing, analytics |
| **Staff** | `staff@voltcharge.com` | `staff123` | Operational access: monitor stations, view chargers, assist charging sessions |
| **Customer** | `driver@voltcharge.com` | `driver123` | Driver account: personal vehicles, initiate charge sessions, view invoices |

---

## 3. Quick Start (Local Development)

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm (for React frontend)

### Backend Setup
1. Open a terminal in the project directory:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
2. Initialize database and seed sample data:
   ```bash
   python -m app.utils.seed_data
   ```
3. Start the FastAPI backend server:
   ```bash
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
   * Or double-click `start_backend.bat`.

- **Swagger UI Interactive API Docs**: [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs)
- **ReDoc API Documentation**: [http://localhost:8000/api/v1/redoc](http://localhost:8000/api/v1/redoc)

### Frontend Setup
1. In another terminal:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   * Or double-click `start_frontend.bat`.
2. Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## 4. Docker Deployment

Deploy the complete multi-container stack (PostgreSQL + FastAPI + React Nginx) with Docker Compose:

```bash
# 1. Clone or navigate to the directory
cd "EV Car Char"

# 2. Build and run containers
docker-compose up --build -d
```

- **Frontend Web Dashboard**: `http://localhost:3000`
- **Backend API & Swagger**: `http://localhost:8000/api/v1/docs`
- **OCPP WebSocket Gateway**: `ws://localhost:9000/ws/ocpp/{charger_code}`

---

## 5. OCPP 1.6-J Hardware Simulator

To simulate a physical EV charger communicating over the OCPP 1.6-J WebSocket protocol:

```bash
cd backend
python -m app.ocpp.simulated_charger
```

The simulator executes:
1. `BootNotification` & `Heartbeat`
2. `StatusNotification` (Preparing &rarr; Charging &rarr; Available)
3. `Authorize` (RFID tag validation)
4. `StartTransaction` & `StopTransaction`
5. High-frequency `MeterValues` (energy Wh, kW, and SoC %)

---

## 6. Running Automated Tests

Run the full pytest suite:

```bash
cd backend
pytest -v
```

All 7 test suites validate authentication, security, RBAC enforcement, session lifecycle, telemetry metering, and automated billing.

---

## 7. Deliverables Checklist

- [x] Complete working source code (backend + frontend)
- [x] PostgreSQL & SQLite schema with SQLAlchemy 2.0 ORM models
- [x] Alembic migration scripts
- [x] FastAPI REST API with Swagger/OpenAPI docs
- [x] Modern React 18 frontend dashboard (Tailwind CSS, Recharts, Lucide Icons)
- [x] OCPP 1.6-J WebSocket protocol engine & hardware simulator
- [x] Docker Compose multi-container configuration
- [x] Complete documentation:
  - [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
  - [docs/API_SPEC.md](docs/API_SPEC.md)
  - [docs/DATABASE_DESIGN.md](docs/DATABASE_DESIGN.md)
  - [docs/TESTING_RESULTS.md](docs/TESTING_RESULTS.md)
