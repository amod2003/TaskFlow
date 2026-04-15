from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.categories import router as categories_router
from app.api.users import router as users_router
from app.api.projects import router as projects_router
from app.api.tasks import router as tasks_router
from app.api.comments import router as comments_router

app = FastAPI(
    title="TaskFlow API",
    description="A project management REST API",
    version="1.0.0",
)

# Allow the Vite dev server (port 5173) to call the API.
# Without this the browser blocks cross-origin requests entirely.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(categories_router)
app.include_router(users_router)
app.include_router(projects_router)
app.include_router(tasks_router)
app.include_router(comments_router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}
