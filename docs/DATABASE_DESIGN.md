# Phase 2: PostgreSQL Database Design & Entity Relationship

## 1. Overview
The database is structured to support EV charging operations, user role-based access control (RBAC), multi-connector chargers, live charging sessions, high-frequency meter values, tariffs, and automated billing.

---

## 2. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    ROLES ||--o{ USERS : "assigned to"
    USERS ||--o| CUSTOMERS : "has customer profile"
    CUSTOMERS ||--o{ VEHICLES : "owns"
    
    STATIONS ||--o{ CHARGERS : "hosts"
    CHARGERS ||--o{ CONNECTORS : "has"
    CHARGERS ||--o{ CHARGER_EVENTS : "logs"
    
    TARIFFS ||--o{ CHARGING_SESSIONS : "rates"
    CUSTOMERS ||--o{ CHARGING_SESSIONS : "initiates"
    VEHICLES ||--o{ CHARGING_SESSIONS : "charged in"
    CONNECTORS ||--o{ CHARGING_SESSIONS : "conducts"
    
    CHARGING_SESSIONS ||--o{ METER_VALUES : "records"
    CHARGING_SESSIONS ||--o| INVOICES : "billed via"
    
    INVOICES ||--o{ PAYMENTS : "paid with"
    PAYMENTS ||--o{ TRANSACTIONS : "processed through"

    USERS {
        uuid id PK
        string email UK
        string hashed_password
        string full_name
        string phone
        uuid role_id FK
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    ROLES {
        uuid id PK
        string name UK
        string description
    }

    CUSTOMERS {
        uuid id PK
        uuid user_id FK, UK
        string customer_code UK
        string rfid_tag UK
        decimal account_balance
        datetime created_at
    }

    VEHICLES {
        uuid id PK
        uuid customer_id FK
        string brand
        string model
        string license_plate UK
        string vin UK
        decimal battery_capacity_kwh
        string connector_type
        datetime created_at
    }

    STATIONS {
        uuid id PK
        string station_code UK
        string name
        string address
        decimal latitude
        decimal longitude
        decimal max_power_kw
        string status
        datetime created_at
    }

    CHARGERS {
        uuid id PK
        uuid station_id FK
        string charger_code UK
        string name
        string model
        string manufacturer
        string serial_number UK
        string status
        string ocpp_protocol
        datetime last_heartbeat
        datetime created_at
    }

    CONNECTORS {
        uuid id PK
        uuid charger_id FK
        int connector_index
        string connector_type
        decimal max_power_kw
        decimal max_voltage
        decimal max_current
        string status
    }

    TARIFFS {
        uuid id PK
        string name
        decimal base_fee
        decimal price_per_kwh
        decimal idle_fee_per_min
        boolean is_active
        datetime created_at
    }

    CHARGING_SESSIONS {
        uuid id PK
        string session_code UK
        uuid customer_id FK
        uuid vehicle_id FK
        uuid connector_id FK
        uuid tariff_id FK
        datetime start_time
        datetime end_time
        decimal total_kwh
        decimal total_cost
        string status
        string stop_reason
        datetime created_at
    }

    METER_VALUES {
        uuid id PK
        uuid session_id FK
        datetime timestamp
        decimal energy_active_import_register
        decimal power_active_import
        decimal current_offered
        decimal voltage
        decimal soc_percentage
    }

    INVOICES {
        uuid id PK
        string invoice_number UK
        uuid session_id FK, UK
        uuid customer_id FK
        decimal total_amount
        decimal tax_amount
        string status
        datetime created_at
    }

    PAYMENTS {
        uuid id PK
        uuid invoice_id FK
        decimal amount
        string payment_method
        string status
        datetime created_at
    }

    TRANSACTIONS {
        uuid id PK
        uuid payment_id FK
        string gateway_reference UK
        decimal amount
        string status
        jsonb metadata
        datetime created_at
    }

    CHARGER_EVENTS {
        uuid id PK
        uuid charger_id FK
        string event_type
        string severity
        string message
        datetime created_at
    }
```

---

## 3. Database Normalization & Constraint Rules
- **3NF Normalization**: Clean separation between hardware hierarchy (`Station` -> `Charger` -> `Connector`), user entities, charging sessions, and financial ledger.
- **Foreign Keys with Cascading Rules**: Controlled cascades (e.g., deleting a charger removes connectors and events; sessions preserve audit records).
- **Unique Constraints**: Unique indices on email, charger serial number, station code, license plate, RFID tag, and session code.
- **High-Frequency Metrics**: `meter_values` table indexed on `(session_id, timestamp)` for rapid time-series dashboard reads.
