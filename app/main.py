from fastapi import FastAPI

app = FastAPI(
    title="TaskFlow API",
    description="A project management REST API",
    version="1.0.0",
)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}


# Routers are included here as they are built (each api branch adds its router)
