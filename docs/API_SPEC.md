# EV Car Charging Management System - API Specification

## 1. Authentication (`/api/v1/auth`)
- `POST /login/access-token` - Authenticate with OAuth2 password flow, returns JWT access and refresh token.
- `POST /register` - Register new customer account.
- `GET /me` - Retrieve authenticated user profile and roles.
- `POST /refresh-token` - Refresh access token using refresh token.

## 2. Stations & Chargers (`/api/v1/stations` & `/api/v1/chargers`)
- `GET /stations` - List charging stations (filter by status, location, pagination).
- `POST /stations` - Create a new charging station (Admin only).
- `GET /stations/{station_id}` - Get detailed station info including chargers and connectors.
- `PUT /stations/{station_id}` - Update station details.
- `DELETE /stations/{station_id}` - Delete station (Admin only).
- `GET /chargers` - List chargers (filter by status, station, connector type).
- `POST /chargers` - Register charger unit under a station.
- `GET /chargers/{charger_id}` - Get charger real-time status and connector specs.
- `PUT /chargers/{charger_id}` - Update charger configuration.
- `DELETE /chargers/{charger_id}` - Unregister charger.

## 3. Charging Sessions (`/api/v1/sessions`)
- `GET /sessions` - Query sessions with filters (status, customer_id, station_id, date range).
- `POST /sessions/start` - Initiate charging session (RemoteStartTransaction).
- `POST /sessions/{session_id}/stop` - Terminate charging session (RemoteStopTransaction).
- `GET /sessions/{session_id}` - Real-time session detail (duration, kWh, cost, SoC).
- `GET /sessions/{session_id}/meter-values` - Time-series telemetry data for the session.

## 4. Customers & Vehicles (`/api/v1/customers` & `/api/v1/vehicles`)
- `GET /customers` - List customers with spending/session stats (Admin/Staff).
- `GET /customers/{customer_id}` - Customer profile with vehicle list and billing history.
- `PUT /customers/{customer_id}` - Update customer details.
- `GET /vehicles` - Query customer vehicles.
- `POST /vehicles` - Register an EV (Brand, Model, Plate, Battery Capacity, Connector).
- `DELETE /vehicles/{vehicle_id}` - Remove vehicle.

## 5. Billing, Invoices & Tariffs (`/api/v1/billing`)
- `GET /tariffs` - List pricing plans (Energy rate, idle fee, connection fee).
- `POST /tariffs` - Create tariff plan (Admin only).
- `GET /invoices` - List invoices with status (PAID, PENDING, FAILED).
- `POST /invoices/{invoice_id}/pay` - Process simulated payment gateway transaction.

## 6. Dashboard & Analytics (`/api/v1/analytics`)
- `GET /analytics/summary` - Aggregate KPI metrics (total stations, active chargers, energy delivered, revenue).
- `GET /analytics/revenue-trend` - Periodic revenue statistics (daily, weekly, monthly).
- `GET /analytics/energy-trend` - Energy consumption metrics over time.
- `GET /analytics/charger-utilization` - Utilization rate by station/charger.

## 7. OCPP 1.6J WebSocket Gateway
- `WS /ws/ocpp/{charger_id}` - Central System OCPP 1.6-J WebSocket endpoint for physical/simulated chargers.
