import logging
import uuid

import mysql.connector
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from logging_config import request_id_var, setup_logging
from routers import comments, labels, projects, statistik, tasks

app = FastAPI(title="Sakura Tasks API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

setup_logging()
log_http = logging.getLogger("sakura.http")
log_db = logging.getLogger("sakura.db")


@app.middleware("http")
async def catat_permintaan(request: Request, call_next):
    id_permintaan = uuid.uuid4().hex[:8]
    token = request_id_var.set(id_permintaan)
    try:
        try:
            respons = await call_next(request)
        except Exception:
            log_http.info("%s %s -> %s", request.method, request.url.path, 500)
            respons = JSONResponse(
                status_code=500,
                content={"detail": "Terjadi kesalahan pada server."},
            )
        else:
            log_http.info(
                "%s %s -> %s",
                request.method,
                request.url.path,
                respons.status_code,
            )
        respons.headers["X-Request-ID"] = id_permintaan
        return respons
    finally:
        request_id_var.reset(token)


@app.exception_handler(mysql.connector.Error)
def database_bermasalah(request: Request, exc: mysql.connector.Error):
    log_db.error("%s %s: %s", request.method, request.url.path, exc, exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Terjadi masalah di database. Coba lagi nanti."},
    )

@app.get("/")
def beranda():
    return {"pesan": "Sakura Tasks API jalan", "dokumentasi": "/docs"}

app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(statistik.router)
app.include_router(comments.router)
app.include_router(labels.router)
