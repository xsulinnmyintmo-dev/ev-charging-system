# Phase 1: Requirements Analysis & System Architecture

## 1. Executive Summary
The **EV Car Charging Management System (EV-CMS)** is an enterprise-grade platform designed to manage, monitor, and monetize electric vehicle charging infrastructure. It supports multi-tier role-based access (Admin, Staff, Customer), real-time charger status monitoring, automated billing, OCPP 1.6J communication with physical/simulated chargers, and analytics dashboards.

---

## 2. Stakeholders & User Roles (RBAC)

| Role | Access Scope | Key Responsibilities |
| :--- | :--- | :--- |
| **Admin** | Global system access | Full platform control: manage stations, tariffs, staff, customers, billing, reports, and system configuration. |
| **Staff / Operator** | Operations & Maintenance | Monitor real-time charger status, start/stop charging sessions remotely, manage faulted/offline chargers, handle local tickets. |
| **Customer (Driver)** | Personal account | Manage personal vehicles, start/stop authorized charging sessions, view real-time charging status, check invoices and payment history. |

---

## 3. High-Level System Architecture

```mermaid
flowchart TD
    subgraph ClientLayer["Client Layer (Web & Mobile Responsive)"]
        ReactUI["React 18 + Vite + Tailwind/CSS\n(Enterprise SaaS Dashboard)"]
        CustomerPortal["Customer Self-Service Views"]
        AdminDashboard["Admin & Staff Management Console"]
    end

    subgraph APILayer["API Gateway & Application Server (FastAPI)"]
        REST["FastAPI REST API Engine\n(Pydantic v2 + OAuth2 JWT)"]
        WS_OCPP["OCPP 1.6J WebSocket Gateway\n(Charge Point Protocol Engine)"]
    end

    subgraph ServiceLayer["Service & Business Logic"]
        AuthSvc["Auth & RBAC Service"]
        StationSvc["Station & Charger Management"]
        SessionSvc["Session & Metering Engine"]
        BillingSvc["Tariff, Invoice & Payment Engine"]
        AnalyticsSvc["Reporting & Aggregation Service"]
    end

    subgraph DataLayer["Persistence & Storage Layer"]
        PostgreSQL[("PostgreSQL Relational DB\n(SQLAlchemy ORM + Alembic)")]
    end

    subgraph HardwareLayer["Charging Infrastructure Layer"]
        PhysicalCP["Physical OCPP 1.6J Charge Points"]
        SimulatedCP["Simulated OCPP 1.6J Hardware Clients"]
    end

    ReactUI -->|HTTPS / REST + JWT| REST
    PhysicalCP -->|WSS / OCPP-J 1.6| WS_OCPP
    SimulatedCP -->|WS / OCPP-J 1.6| WS_OCPP
    
    REST --> ServiceLayer
    WS_OCPP --> ServiceLayer
    ServiceLayer --> PostgreSQL
```

---

## 4. Module Specifications

### Module A: Authentication & User Management
- **Security:** Argon2/Bcrypt password hashing with JWT Bearer tokens (access + refresh tokens).
- **Entities:** `users`, `roles`, `permissions`, `audit_logs`.
- **RBAC Matrix:**
  - Route guards on FastAPI endpoints (`Depends(get_current_active_user)`, `RoleChecker(["admin", "staff"])`).
  - Frontend protected route wrappers.

### Module B & I: Dashboard & Analytics Engine
- **KPI Metrics:**
  - Active stations / total stations.
  - Charger status breakdown: Available, Charging, Preparing, Finishing, Faulted, Offline, Maintenance.
  - Energy delivered (kWh) across daily, weekly, monthly ranges.
  - Revenue generated ($ / Local currency).
- **Visualizations:**
  - Revenue trend chart (Recharts).
  - Energy consumption curve.
  - Charger utilization heatmap.

### Module C & D: Charging Station & Charger Management
- **Hierarchical Layout:**
  - **Station:** Name, address, coordinates (lat/lng), total power limit, operational schedule, active tariffs.
  - **Charger (EVSE):** Charger UID, serial number, brand, model, status, firmware version.
  - **Connector:** Connector ID (1, 2...), Type (CCS2, Type 2, CHAdeMO, GB/T), max power (kW), current/voltage ratings.

### Module E: Session Management & Charging Lifecycle
- **State Machine:**
  `AVAILABLE` &rarr; `PREPARING` (Plugged) &rarr; `CHARGING` &rarr; `FINISHING` &rarr; `AVAILABLE` (or `FAULTED`).
- **Telemetry:** Continuous `MeterValues` recording energy reading (Wh), active power (kW), SoC (%), and temperature.

### Module F & G: Customer & Vehicle Fleet Management
- **Customer Profiles:** Contact info, billing address, account balance, saved payment methods.
- **Vehicles:** Make, model, year, license plate, VIN, battery capacity (kWh), compatible connector types, max AC/DC charging speed.

### Module H: Tariffs, Invoicing & Payments
- **Tariff Structure:**
  - Base fee (connection fee).
  - Energy rate ($/kWh) with peak/off-peak pricing capabilities.
  - Idle fee ($/min after charging completes).
- **Billing Pipeline:** Automatic cost calculation upon `StopTransaction`, generating an immutable `invoice` and recording payment status (`PENDING`, `COMPLETED`, `FAILED`).

### Module J: OCPP 1.6J Protocol Implementation
- **Transport:** WebSocket (`ws://` and `wss://`) subprotocol `ocpp1.6`.
- **Core Action Handlers:**
  - `BootNotification` &rarr; Register charger, sync heartbeat interval.
  - `Heartbeat` &rarr; Update charger liveness timestamp.
  - `StatusNotification` &rarr; Update EVSE & connector status.
  - `Authorize` &rarr; Check RFID / Customer tag validity.
  - `StartTransaction` / `StopTransaction` &rarr; Session lifecycle control.
  - `MeterValues` &rarr; Periodic telemetry updates.
  - `RemoteStartTransaction` / `RemoteStopTransaction` &rarr; Cloud-to-charger control.

---

## 5. Technology Stack Decisions & Specifications

| Component | Technology | Rationale |
| :--- | :--- | :--- |
| **Backend Framework** | FastAPI (Python 3.11+) | Native async support for WebSockets (OCPP), automatic OpenAPI docs, Pydantic type safety. |
| **ORM / Migration** | SQLAlchemy 2.0 + Alembic | Industry standard for async/sync PostgreSQL mapping and version-controlled migrations. |
| **Database** | PostgreSQL 15+ | Reliable relational ACID storage for financial invoices, sessions, and hierarchical assets. |
| **Frontend Framework** | React 18 + Vite | High-performance bundling, modular ecosystem, rapid UI development. |
| **Styling & Icons** | Tailwind CSS + Lucide React | Modern enterprise aesthetic (dark green / emerald palette, clean cards, responsive layouts). |
| **Charts** | Recharts | Composable declarative SVG charting for metrics and telemetry. |
| **Deployment / Dev** | Docker Compose | Reproducible environment for PostgreSQL, Backend API, and Frontend. |

---

## 6. Directory Layout Blueprint

```text
EV Car Char/
├── docker-compose.yml
├── .env.example
├── README.md
├── docs/
│   ├── ARCHITECTURE.md
│   └── API_SPEC.md
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── migrations/
│   └── app/
│       ├── main.py
│       ├── core/
│       │   ├── config.py
│       │   ├── security.py
│       │   └── logging.py
│       ├── database/
│       │   ├── connection.py
│       │   └── base.py
│       ├── models/
│       ├── schemas/
│       ├── routers/
│       ├── services/
│       ├── repositories/
│       ├── ocpp/
│       │   ├── server.py
│       │   ├── handlers.py
│       │   └── router.py
│       └── utils/
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── vite.config.js
    ├── index.html
    └── src/
        ├── App.jsx
        ├── main.jsx
        ├── components/
        ├── layouts/
        ├── pages/
        ├── services/
        ├── hooks/
        └── context/
```

---

## 7. Next Steps & Roadmap
- **Phase 2:** Relational database ERD design, PostgreSQL schema definition in SQLAlchemy 2.0 models, and Alembic migration setup.
- **Phase 3:** FastAPI REST endpoints, CRUD services, and validation schemas.
- **Phase 4:** React frontend UI components, navigation, and dashboards.
- **Phase 5-8:** Backend-frontend integration, OCPP 1.6J WebSocket engine, session lifecycle, and automated billing.
