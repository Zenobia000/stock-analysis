"""FastAPI v2 entrypoint — pure JSON API for the React frontend.

No Jinja2 / no HTML rendering anywhere. CORS is enabled for the Vite dev
server (default :5173). Static `/static` mount is dropped; assets are
served by the React build pipeline.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers import blocks, stocks, tabs

app = FastAPI(
    title="uanalyze stock-analysis API",
    version="2.0.0",
    description="JSON API powering the React dashboard.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5180",
        "http://127.0.0.1:5180",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tabs.router)
app.include_router(blocks.router)
app.include_router(stocks.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
