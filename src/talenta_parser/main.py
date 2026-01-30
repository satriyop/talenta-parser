"""FastAPI application entry point."""

from fastapi import FastAPI

from talenta_parser import __version__
from talenta_parser.api.routes import router

app = FastAPI(
    title="Talenta Parser API",
    description="PDF resume parser with traditional, AI vision, and hybrid extraction.",
    version=__version__,
)

app.include_router(router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}
