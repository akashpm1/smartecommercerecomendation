from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from database import client
from fastapi.middleware.cors import CORSMiddleware
# Import models so the document types remain available to the API.
from models.user import User
from models.product import Product
from models.review import Review
from models.recommendation import Recommendation

# Import API routers
from api.users import router as users_router
from api.products import router as products_router
from api.reviews import router as reviews_router
from api.recommendations import router as recommendations_router


# --------------------------------------------------
# Create database tables
# --------------------------------------------------

client.admin.command("ping")


# --------------------------------------------------
# Create FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="Smart E-Commerce Recommendation System",
    description="Multi-Agent AI powered e-commerce recommendation system",
    version="1.0.0"
)


# --------------------------------------------------
# CORS
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# Home
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Smart E-Commerce Recommendation System API",
        "status": "running"
    }


# --------------------------------------------------
# Health Check
# --------------------------------------------------

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database": "connected"
    }


# --------------------------------------------------
# Register Routers
# --------------------------------------------------

app.include_router(
    users_router
)

app.include_router(
    products_router
)

app.include_router(
    reviews_router
)

app.include_router(
    recommendations_router
)


# --------------------------------------------------
# Startup
# --------------------------------------------------

@app.on_event("startup")
def startup_event():
    print("======================================")
    print("Smart E-Commerce Recommendation System")
    print("======================================")
    print("DATABASE CONNECTED")
    print("FASTAPI SERVER STARTED")
    print("======================================")


# --------------------------------------------------
# Shutdown
# --------------------------------------------------

@app.on_event("shutdown")
def shutdown_event():
    print("FastAPI server stopped.")