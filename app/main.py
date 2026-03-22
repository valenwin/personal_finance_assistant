from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.database.db import init_db
from app.routers import upload, analyze, chat

app = FastAPI(title="Personal Finance Assistant", version="1.0.0")

init_db()

app.include_router(upload.router)
app.include_router(analyze.router)
app.include_router(chat.router)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def serve_ui():
    return FileResponse("static/index.html")