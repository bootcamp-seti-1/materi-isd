import logging
from itertools import count

import mysql.connector
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.types import Message, Receive, Scope, Send

from routers import comments, labels, projects, statistik, tasks

# INFO diperlukan agar log permintaan tampil di terminal server.
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s %(message)s",
)

http_logger = logging.getLogger("sakura.http")
# Counter per worker membuat ID berbeda; format hex di bawah selalu 8 karakter.
request_ids = count(1)


class RequestLoggedFastAPI(FastAPI):
    """Tambahkan request ID dan log di lapisan luar FastAPI, termasuk respons 500."""

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        # Scope selain HTTP (misalnya lifespan) tidak memiliki respons HTTP.
        if scope["type"] != "http":
            await super().__call__(scope, receive, send)
            return

        request_id = f"{next(request_ids) & 0xFFFFFFFF:08x}"
        # Jika aplikasi gagal sebelum mengirim respons, catat status sebagai 500.
        status_code = 500

        async def send_with_request_id(message: Message) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message["status"]
                headers = list(message.get("headers", []))
                # ASGI memakai nama header lowercase dalam bentuk byte.
                headers.append((b"x-request-id", request_id.encode("ascii")))
                message["headers"] = headers
            await send(message)

        try:
            await super().__call__(scope, receive, send_with_request_id)
        finally:
            # finally tetap mencatat request bila terjadi exception yang diteruskan.
            http_logger.info(
                "%s %s -> %s",
                scope["method"],
                scope["path"],
                status_code,
            )


app = RequestLoggedFastAPI(title="Sakura Tasks API", version="0.2.0")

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

@app.exception_handler(mysql.connector.Error)
def database_bermasalah(request: Request, exc: mysql.connector.Error):
    print(f"[DB ERROR] {request.method} {request.url.path}: {exc}")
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
