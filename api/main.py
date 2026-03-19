"""
api/main.py — Bangladesh National Cricket Team API
Private, gated access. API key required for every endpoint.
Run: uvicorn api.main:app --reload
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm

from .auth import authenticate_user, create_access_token, hash_password, UserCreate, Token
from .database import execute_db, query_one
from .admin import router as admin_router
from .payment import router as payment_router
from .applications import router as apply_router
from .endpoints.national import router as national_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    db_path = os.getenv("DATABASE_PATH", "bd_cricket.db")
    if not os.path.exists(db_path):
        try:
            from database.migrate import run
            run()
        except Exception as e:
            print(f"[startup] Migration: {e}")
    yield


app = FastAPI(
    title="Bangladesh Cricket Stats API",
    description=(
        "Private API for Bangladesh national cricket team statistics. "
        "Tests, ODIs, T20Is from 2000–2026+. All access requires an approved API key. "
        "Apply at /apply. Contact: admin@bdcricapi.com"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

origins = os.getenv("ALLOWED_ORIGINS", "").split(",") if os.getenv("ALLOWED_ORIGINS") else []
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins else ["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.middleware("http")
async def audit_middleware(request: Request, call_next):
    response = await call_next(request)
    try:
        api_key = request.headers.get("authorization", "").replace("Bearer ", "")[:20]
        user = query_one("SELECT user_id FROM users WHERE api_key=?", (api_key + "%",)) if api_key else None
        execute_db(
            "INSERT INTO api_request_log(user_id,api_key,endpoint,method,status_code,ip_address) VALUES(?,?,?,?,?,?)",
            (user["user_id"] if user else None, api_key[:12]+"...",
             str(request.url.path), request.method, response.status_code,
             request.client.host if request.client else "unknown"),
        )
    except Exception:
        pass
    return response


app.include_router(national_router)
app.include_router(admin_router)
app.include_router(payment_router)
app.include_router(apply_router)


@app.post("/auth/register", tags=["Auth"])
def register(user: UserCreate):
    if query_one("SELECT 1 FROM users WHERE username=?", (user.username,)):
        raise HTTPException(status_code=400, detail="Username taken.")
    uid = execute_db(
        "INSERT INTO users(username,email,password_hash,role,plan,calls_limit,is_approved) VALUES(?,?,?,?,?,?,?)",
        (user.username, user.email, hash_password(user.password), "free", "none", 0, 0),
    )
    return {"message": "Registered. Apply for API access at POST /apply", "user_id": uid}


@app.post("/auth/token", response_model=Token, tags=["Auth"])
def login(form: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form.username, form.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": create_access_token({"sub": user["username"]}), "token_type": "bearer"}


@app.get("/health", tags=["System"])
def health():
    return {"status": "ok", "service": "Bangladesh Cricket Stats API", "version": "1.0.0"}


@app.get("/", tags=["System"])
def root():
    return {
        "service": "Bangladesh Cricket Stats API",
        "access": "Private — API key required. Apply at POST /apply",
        "formats": ["TEST", "ODI", "T20I"],
        "coverage": "2000–2026+ (auto-updated after every match)",
        "plans": {
            "starter":    "৳2,000/month — 10K calls/day — match results, player stats",
            "pro":        "৳8,000/month — 100K calls/day — + rankings, venue stats",
            "enterprise": "৳50,000+/month — unlimited — + AI predictions, raw data export",
        },
        "contact": "admin@bdcricapi.com",
        "docs": "/docs",
    }
