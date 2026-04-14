from fastapi import FastAPI

from app.api.auth import router as auth_router

app = FastAPI(
    title="TaskFlow API",
    description="A project management REST API",
    version="1.0.0",
)

app.include_router(auth_router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}
