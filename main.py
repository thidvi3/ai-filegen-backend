from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from organizer import Organizer
from config import INBOX_DIR, OUTPUT_DIR
import uvicorn
import shutil
import os

# Create FastAPI app
app = FastAPI(title="AI Organizer (llama3:8b)")

# Allow frontend to connect to backend (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all origins (for testing)
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Root route for testing
@app.get("/")
def home():
    return {"message": "Backend is running successfully!"}


# 📤 Upload endpoint
@app.post("/upload")
async def upload(files: list[UploadFile] = File(...)):
    saved = []
    for f in files:
        if f.filename:
            path = INBOX_DIR / f.filename
            with open(path, "wb") as out:
                shutil.copyfileobj(f.file, out)
            saved.append(f.filename)
    return {"uploaded": saved}


# 🧠 Organize files using AI
@app.post("/organize")
async def organize():
    return Organizer().organize()


# 🌳 Get organized folder tree
@app.get("/tree")
async def tree():
    tree = {}
    for root, _, files in os.walk(OUTPUT_DIR):
        rel = os.path.relpath(root, OUTPUT_DIR)
        parts = rel.split(os.sep) if rel != "." else []
        node = tree
        for p in parts:
            node = node.setdefault(p, {})
        node["__files"] = sorted(files)
    return tree


# 🔥 Run directly (useful when testing)
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
