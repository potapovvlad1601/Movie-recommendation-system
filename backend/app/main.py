from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import engine, get_db
from app.core.security import hash_password

from app.models.user import User
from app.schemas.user import UserCreate, UserResponse

from app.api.auth import router as auth_router
from app.api.movies import router as movies_router
from app.api.user_movies import router as user_movies_router

import uvicorn
app = FastAPI(
    title="Movie Recommendation System",
    description="Backend API for a movie recommendation system",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(movies_router)
app.include_router(user_movies_router)

@app.get("/")
async def root():
    return {
        "message": "Movie Recommendation System API",
        "status": "running"
    }


@app.get("/api/health")
async def health_check():
    return {
        "status": "ok"
    }


@app.get("/api/health/db")
async def database_health_check():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))

    return {
        "database": "connected",
        "result": result.scalar()
    }

@app.post("/api/users", response_model=UserResponse)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hash_password(user_data.password)
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user

# Найти все процессы tasklist | findstr python
# Найти netstat -ano | findstr :8000

# Запуск в консоли python -m uvicorn app.main:app --reload

# Убить все процессы taskkill /F /IM python.exe
# Убить процес taskkill /PID 19004 /F


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )

# План
#1. FastAPI
#       ↓
#2. PostgreSQL
#       ↓
#3. SQLAlchemy
#       ↓
#4. Alembic
#       ↓
#5. User model
#       ↓
#6. Registration / Login
#       ↓
#7. JWT authentication
#       ↓
#8. TMDB API
#       ↓
#9. Movie endpoints
#       ↓
#10. Favorites / Watchlist / Ratings
#       ↓
#11. Recommendation Engine
#       ↓
#12. Tests         ← сейчас