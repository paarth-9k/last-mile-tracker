# Last-Mile Logistics Tracker

A full-stack, role-based logistics management system built to handle consignment routing, dynamic rate calculation, and real-time delivery tracking.

## Architecture
* **Backend:** FastAPI (Python), SQLAlchemy, SQLite, JWT Authentication, bcrypt
* **Frontend:** React, Vite, Tailwind CSS v3, React Router
* **Design System:** Custom Neoclassical UI (Marble, Charcoal, Gold)

## Core Features
1. **Role-Based Access Control (RBAC):** Distinct portals for Admins, Agents, and Customers.
2. **Algorithmic Rate Engine:** Dynamically calculates shipping charges comparing actual vs. volumetric weight, zonal distances, and payment types (e.g., COD surcharges).
3. **Delivery State Machine:** Enforces strict transition rules (PENDING → ASSIGNED → PICKED_UP → IN_TRANSIT → DELIVERED).
4. **Secure JWT Routing:** Front-end routes and backend endpoints are heavily protected against unauthorized access.

## Quick Start Guide

### 1. Backend Setup
Navigate to the backend directory, initialize the environment, and start the server:

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
*(The backend runs on http://127.0.0.1:8000)*

### 2. Frontend Setup
Navigate to the frontend directory, install dependencies, and start the development server:

```bash
cd frontend
npm install
npm run dev
```
*(The frontend runs on http://localhost:5173)*

### 3. Test Credentials
Access the specific role-based portals using the following demo accounts:
* **Admin Portal:** admin@unthinkable.com / admin123
* **Agent Portal:** agent@unthinkable.com / agent123
* **Customer Portal:** customer@unthinkable.com / customer123