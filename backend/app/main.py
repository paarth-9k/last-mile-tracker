from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Core API for Logistics Routing and Rate Engine"
)

# Allow React frontend to communicate with the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # We will lock this down to localhost:3000 later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "System is operational"}