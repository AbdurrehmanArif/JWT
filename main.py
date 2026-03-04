from fastapi import FastAPI
from routes import auth_router, users_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="User Text Analysis API",
    description="API for managing users and analyzing text with JWT authentication",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(users_router)

@app.get("/")
async def root():
    return {
        "message": "Welcome to User Text Analysis API",
        "version": "1.0.0",
        "endpoints": {
            "auth": "/auth (register/login)",
            "users": "/users (protected)",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}