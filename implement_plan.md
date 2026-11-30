# PROJECT: EV CAR CHARGING MANAGEMENT SYSTEM

Act as a Senior Full-Stack Software Engineer, System Architect, UI/UX Designer, and Database Engineer.

Your task is to design, develop, test, and implement a complete, professional EV Car Charging Management System.

Do not just generate code snippets. Build a complete working project with frontend, backend, database, API integration, and documentation.

## 1. TECHNOLOGY STACK

Backexxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxnd:

- Python 3.11+
- FastAPI
- SQLAlchemy ORM
- Pydantic
- REST API

Database:

- PostgreSQL
- Proper relational database design
- Foreign keys and constraints

Frontend:

- React.js
- Vite
- JavaScript
- HTML5
- CSS3
- Lucide React Icons
- Recharts for dashboard analytics

Development:

- VS Code
- Git
- Docker Compose
- Swagger / OpenAPI

## 2. SYSTEM MODULES

Develop the following modules:

### A. Authentication & User Management

- Admin login
- Staff login
- Customer accounts
- Role-based access control
- Password hashing
- JWT authentication
- User profile management

### B. Dashboard

Display:

- Total charging stations
- Total chargers
- Available chargers
- Currently charging chargers
- Offline chargers
- Total charging sessions
- Total energy consumption (kWh)
- Total revenue
- Daily, weekly, and monthly statistics
- Revenue charts
- Energy consumption charts
- Recent charging activities

### C. Charging Station Management

- Add new charging stations
- Edit station information
- Delete stations
- Station name
- Station ID
- Address and location
- GPS coordinates
- Number of chargers
- Operating status
- Station details

### D. EV Charger Management

- Charger ID
- Charger name
- Station assignment
- Charger manufacturer
- Charger model
- Connector type (CCS2, Type 2, CHAdeMO, GB/T)
- Charging power (kW)
- Voltage
- Current
- Price per kWh
- Charger status

Charger statuses:

- Available
- Charging
- Preparing
- Finishing
- Faulted
- Offline
- Maintenance

### E. Charging Session Management

- Start charging session
- Stop charging session
- Session ID
- Customer information
- Vehicle information
- Charger information
- Start time
- End time
- Energy consumption
- Charging duration
- Charging cost
- Session status

Calculate charging costs automatically based on energy consumption and configured electricity prices.

### F. Customer Management

- Customer registration
- Customer ID
- Full name
- Phone number
- Email
- Vehicle information
- Charging history
- Total spending

### G. Vehicle Management

- Vehicle brand
- Vehicle model
- License plate
- Battery capacity
- Connector compatibility
- Customer ownership

### H. Payment & Billing

- Charging invoices
- Payment records
- Payment methods
- Payment status
- Transaction history
- Revenue reports

Use a simulated payment system initially. Keep payment gateway integration modular.

### I. Reports & Analytics

- Daily revenue
- Monthly revenue
- Annual revenue
- Energy consumption reports
- Charger utilization
- Station performance
- Customer activity
- Export reports to CSV and PDF

### J. OCPP Integration

Design the system architecture to support OCPP 1.6J initially and allow future OCPP 2.0.1 support.

Include:

- Charger connection management
- BootNotification
- Heartbeat
- StatusNotification
- Authorize
- StartTransaction
- StopTransaction
- MeterValues
- RemoteStartTransaction
- RemoteStopTransaction

Use WebSocket communication for OCPP. Do not pretend simulated chargers are real hardware.

## 3. FRONTEND DESIGN

Create a modern, professional EV charging management dashboard.

Design inspiration:

- Enterprise SaaS dashboard
- Modern EV charging platforms
- Clean and minimal UI
- Professional green, dark green, white, and light gray color palette

Layout:

- Left sidebar navigation
- Top navigation bar
- Dashboard overview
- Responsive content area
- Data tables
- Charts and analytics
- Search and filtering
- Modal forms
- Confirmation dialogs
- Loading indicators
- Error notifications

Sidebar navigation:

1. Dashboard
2. Stations
3. Chargers
4. Charging Sessions
5. Customers
6. Vehicles
7. Payments
8. Reports
9. Settings
10. Logout

Make the interface responsive for desktop, tablet, and mobile.

## 4. DATABASE DESIGN

Create normalized PostgreSQL tables:

- users
- roles
- customers
- vehicles
- stations
- chargers
- connectors
- charging_sessions
- meter_values
- tariffs
- invoices
- payments
- transactions
- charger_events

Define:

- Primary keys
- Foreign keys
- Relationships
- Unique constraints
- Indexes
- Created_at and updated_at timestamps

Use SQLAlchemy models and database migrations with Alembic.

## 5. BACKEND REQUIREMENTS

Organize FastAPI using a clean modular architecture.

Example:

backend/
app/
main.py
core/
config.py
security.py
database/
connection.py
base.py
models/
schemas/
routers/
services/
repositories/
middleware/
ocpp/
utils/

Requirements:

- RESTful API architecture
- Input validation
- Error handling
- Authentication and authorization
- Database transactions
- Pagination
- Search and filtering
- API documentation
- Environment variables
- Logging

## 6. FRONTEND ARCHITECTURE

Organize React components properly.

Example:

frontend/
src/
components/
layouts/
pages/
services/
hooks/
context/
assets/
utils/
App.jsx
main.jsx

Requirements:

- Reusable components
- API service layer
- Protected routes
- Authentication context
- Form validation
- State management
- Responsive design
- Proper loading and error states

## 7. DEVELOPMENT WORKFLOW

Follow these instructions strictly:

PHASE 1: Analyze requirements and create the system architecture.

PHASE 2: Design the PostgreSQL database and relationships.

PHASE 3: Build the FastAPI backend and all API endpoints.

PHASE 4: Build the React frontend and dashboard UI.

PHASE 5: Connect frontend, backend, and PostgreSQL.

PHASE 6: Implement authentication and authorization.

PHASE 7: Implement charging session management and billing.

PHASE 8: Implement OCPP architecture and simulated charger testing.

PHASE 9: Test all features and fix errors.

PHASE 10: Create complete documentation and deployment configuration.

## 8. IMPORTANT CODING RULES

- Work directly inside the project workspace.
- Create actual files and folders.
- Do not provide only theoretical explanations.
- Do not leave unfinished placeholder components.
- Do not use mock data when a real database connection is expected.
- Seed sample data only for development and testing.
- Ensure frontend and backend communicate correctly.
- Test every API endpoint.
- Fix all runtime errors.
- Maintain clean and readable code.
- Never expose passwords, API keys, or secrets.
- Use environment variables for configuration.
- Implement proper security practices.
- Keep the system modular and scalable.

## 9. FINAL DELIVERABLES

Provide:

1. Complete source code.
2. PostgreSQL database schema.
3. Database migration files.
4. Backend API.
5. React frontend.
6. OCPP integration module.
7. Docker Compose configuration.
8. .env.example file.
9. README.md with setup instructions.
10. API documentation.
11. Testing results.

## FINAL INSTRUCTION

Start by inspecting the current workspace.

If an existing project is present, inspect and improve it instead of unnecessarily recreating everything.

Then create a development plan and begin implementing the project phase by phase.

Do not stop after generating the architecture or project structure. Continue implementing, running, testing, debugging, and integrating the application until the core system works end to end.

If a requirement is too large to finish in one pass, maintain a TODO list and continue with the highest-priority unfinished task.
