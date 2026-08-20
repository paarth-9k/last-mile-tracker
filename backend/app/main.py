from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings

from app.routers import orders, auth

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Core API for Logistics Routing and Rate Engine"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(orders.router)

@app.get("/health")
def health_check():
    return {"status": "ok"}