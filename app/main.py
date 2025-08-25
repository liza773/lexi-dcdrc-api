from fastapi import FastAPI
from app.api import routes_cases, routes_meta
from app.core.config import settings

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="DCDRC case search API that mirrors Jagriti portal results."
)

app.include_router(routes_meta.router, tags=["meta"])
app.include_router(routes_cases.router, tags=["cases"])

@app.get("/healthz")
async def healthz():
    return {"ok": True, "mode": settings.mode}
