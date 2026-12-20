import logging
import secrets
import sys

import mysql.connector
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from routers import comments, labels, projects, statistik, tasks

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger_http = logging.getLogger("sakura.http")
logger_http.setLevel(logging.INFO)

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


@app.middleware("http")
async def log_request(request: Request, call_next):
    request_id = secrets.token_hex(4)
    request.state.request_id = request_id

    try:
        response = await call_next(request)
    except Exception:
        logger_http.info("%s %s -> %s", request.method, request.url.path, 500)
        raise

    response.headers["X-Request-ID"] = request_id
    logger_http.info(
        "%s %s -> %s",
        request.method,
        request.url.path,
        response.status_code,
    )
    return response


@app.exception_handler(mysql.connector.Error)
def database_bermasalah(request: Request, exc: mysql.connector.Error):
    print(f"[DB ERROR] {request.method} {request.url.path}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Terjadi masalah di database. Coba lagi nanti."},
        headers={"X-Request-ID": request.state.request_id},
    )


@app.exception_handler(Exception)
def kesalahan_tidak_terduga(request: Request, exc: Exception):
    logger_http.exception(
        "request gagal %s %s",
        request.method,
        request.url.path,
        exc_info=exc,
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"},
        headers={"X-Request-ID": request.state.request_id},
    )


@app.get("/")
def beranda():
    return {"pesan": "Sakura Tasks API jalan", "dokumentasi": "/docs"}

app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(statistik.router)
app.include_router(comments.router)
app.include_router(labels.router)
