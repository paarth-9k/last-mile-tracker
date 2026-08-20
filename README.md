# Last-Mile Tracker

A comprehensive full-stack logistics and delivery management platform. This application features role-based dashboards (Admin, Field Agent, and Customer), automated order assignment based on pincode zoning, and secure authentication to streamline last-mile delivery operations.

## 🚀 Live Demo
* **Frontend (Vercel):** *[Insert your live Vercel URL here]*
* **Backend API (Render):** `https://last-mile-tracker-n6e9.onrender.com/api`

### 🔑 Demo Test Accounts
The cloud database is pre-seeded with the following accounts to test role-based access (Password for all accounts is `password123`):
* **Admin:** `admin@unthinkable.com`
* **Field Agent:** `agent@unthinkable.com` *(Pre-assigned to South Zone / Pincode: 600127)*
* **Customer:** `customer@unthinkable.com`

---

## 🛠️ Tech Stack

**Frontend**
* React.js (Vite)
* Tailwind CSS
* React Router & Context API (State Management)
* Axios (API Integration)
* Hosted on **Vercel**

**Backend**
* Python 3.11
* FastAPI (RESTful API logic)
* SQLAlchemy & Pydantic (ORM & Data Validation)
* bcrypt & JWT (Authentication)
* Hosted on **Render**

**Database**
* PostgreSQL (Deployed on Render)
* psycopg3 driver

---

## 💻 Local Development Setup

If you wish to run this project locally, follow these steps:

### 1. Database & Backend Setup
Navigate to the `backend` directory and set up your Python environment:

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the `backend` directory with the following variables:
```env
DATABASE_URL=postgresql+psycopg://username:password@localhost/last_mile_db
PROJECT_NAME=LastMileTracker
SECRET_KEY=your_super_secret_jwt_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

Initialize the local database and run the server:
```bash
python -c "from app.database import Base, engine; Base.metadata.create_all(bind=engine)"
uvicorn app.main:app --reload --port 10000
```

### 2. Frontend Setup
Open a new terminal, navigate to the `frontend` directory:

```bash
cd frontend
npm install
```

Create a `.env` file in the `frontend` directory:
```env
VITE_API_URL=http://localhost:10000/api
```

Start the Vite development server:
```bash
npm run dev
```

---
