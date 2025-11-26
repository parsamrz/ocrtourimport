from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from starlette.requests import Request
from pathlib import Path
from typing import List
from uuid import uuid4
import shutil
import time
import asyncio
import pandas as pd
import os
import fitz  # PyMuPDF

# Reuse existing pipeline
from main import extract_from_image

APP_DIR = Path(__file__).parent
BASE_DIR = APP_DIR
TMP_DIR = BASE_DIR / "tmp"
OUTPUT_DIR = BASE_DIR / "outputs"
TEMPLATE_DIR = BASE_DIR / "template"
STATIC_DIR = BASE_DIR / "static"

TMP_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Tour Package Converter")

# CORS for local use
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static and templates
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATE_DIR))

# In-memory progress store {upload_id: {status, progress, filename, result_paths}}
UPLOADS = {}
TTL_SECONDS = 300  # 5 minutes
MAX_CONCURRENCY = 3
PROCESS_SEM = asyncio.Semaphore(MAX_CONCURRENCY)

# Optional override for pdf2image on Windows
POPPLER_PATH = None  # deprecated when using PyMuPDF

async def cleanup_periodic():
    """Periodically delete files older than TTL in tmp and outputs, and prune UPLOADS."""
    while True:
        now = time.time()
        for folder in (TMP_DIR, OUTPUT_DIR):
            for p in folder.glob("**/*"):
                try:
                    if p.is_file():
                        if now - p.stat().st_mtime > TTL_SECONDS:
                            p.unlink(missing_ok=True)
                    elif p.is_dir():
                        # remove empty dirs
                        if not any(p.iterdir()):
                            p.rmdir()
                except Exception:
                    pass
        # prune uploads
        for uid, meta in list(UPLOADS.items()):
            if now - meta.get("ts", now) > TTL_SECONDS:
                UPLOADS.pop(uid, None)
        await asyncio.sleep(30)

@app.on_event("startup")
async def on_startup():
    asyncio.create_task(cleanup_periodic())

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("home.html", {"request": request})

@app.post("/upload")
async def upload_files(
    request: Request,
    files: List[UploadFile] = File(...),
    convert_to: str = Form("CSV")
):
    results = []
    for f in files:
        uid = uuid4().hex
        UPLOADS[uid] = {"status": "queued", "progress": 0, "filename": f.filename, "ts": time.time()}
        # basic validation
        if getattr(f, "size", None) and f.size > 10 * 1024 * 1024:  # 10MB
            UPLOADS[uid]["status"] = "error"
            UPLOADS[uid]["error"] = "File too large (max 10MB)"
            UPLOADS[uid]["progress"] = 100
            results.append({"id": uid})
            continue
        # save temp file (use thread offload to avoid blocking loop)
        temp_path = TMP_DIR / f"{uid}_{f.filename}"
        def _save_file():
            with temp_path.open("wb") as out:
                shutil.copyfileobj(f.file, out)
        await asyncio.to_thread(_save_file)
        # kick off background processing per file with concurrency control
        asyncio.create_task(process_file(uid, temp_path, convert_to))
        results.append({"id": uid})
    return JSONResponse({"uploads": results})

async def process_file(uid: str, temp_path: Path, convert_to: str):
    ephemeral_paths = [temp_path]
    try:
        UPLOADS[uid]["status"] = "processing"
        UPLOADS[uid]["progress"] = 10
        suffix = temp_path.suffix.lower()
        img_paths = []
        if suffix == ".pdf":
            UPLOADS[uid]["status"] = "converting-pdf"
            UPLOADS[uid]["progress"] = 15
            def _convert_pdf_to_combined(pdf_path: Path) -> Path:
                from PIL import Image
                try:
                    doc = fitz.open(pdf_path)
                except Exception as e:
                    raise RuntimeError(f"Failed to open PDF: {e}")
                page_images = []
                for i in range(min(3, doc.page_count)):
                    page = doc.load_page(i)
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # upscale for clarity
                    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    page_images.append(img)
                if not page_images:
                    raise RuntimeError("PDF appears empty or unreadable.")
                widths = [im.width for im in page_images]
                heights = [im.height for im in page_images]
                total_height = sum(heights)
                max_width = max(widths)
                combined = Image.new("RGB", (max_width, total_height), color=(255, 255, 255))
                y = 0
                for im in page_images:
                    combined.paste(im, (0, y))
                    y += im.height
                combined_path = TMP_DIR / f"{uid}_combined.jpg"
                combined.save(str(combined_path), "JPEG", quality=90)
                doc.close()
                return combined_path
            combined_path = await asyncio.to_thread(_convert_pdf_to_combined, temp_path)
            img_paths = [combined_path]
            ephemeral_paths.append(combined_path)
        else:
            img_paths = [temp_path]

        UPLOADS[uid]["progress"] = 25
        UPLOADS[uid]["status"] = "extracting"

        async with PROCESS_SEM:
            all_hotels = []
            for i, img in enumerate(img_paths):
                def _extract_one():
                    table = extract_from_image(str(img))
                    return [h.model_dump() for h in table.hotels]
                hotels = await asyncio.to_thread(_extract_one)
                all_hotels.extend(hotels)
                UPLOADS[uid]["progress"] = 25 + int(50 * (i + 1) / max(1, len(img_paths)))

            def _write_output():
                df = pd.DataFrame(all_hotels)
                out_uid = uuid4().hex
                if convert_to.upper() == "EXCEL":
                    out_file = OUTPUT_DIR / f"{out_uid}.xlsx"
                    df.to_excel(out_file, index=False)
                    mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                else:
                    out_file = OUTPUT_DIR / f"{out_uid}.csv"
                    df.to_csv(out_file, index=False, encoding="utf-8")
                    mime = "text/csv"
                return out_file, mime
            out_file, mime = await asyncio.to_thread(_write_output)

        UPLOADS[uid]["progress"] = 100
        UPLOADS[uid]["status"] = "done"
        UPLOADS[uid]["download"] = {"url": f"/download/{out_file.name}", "mime": mime, "name": out_file.name}
        UPLOADS[uid]["ts"] = time.time()
    except Exception as e:
        UPLOADS[uid]["status"] = "error"
        UPLOADS[uid]["error"] = str(e)
        UPLOADS[uid]["progress"] = 100
        UPLOADS[uid]["ts"] = time.time()
    finally:
        for p in ephemeral_paths:
            try:
                if p.exists():
                    p.unlink(missing_ok=True)
            except Exception:
                pass

@app.get("/progress/{uid}")
async def get_progress(uid: str):
    meta = UPLOADS.get(uid)
    if not meta:
        return JSONResponse({"status": "expired"})
    return JSONResponse(meta)

@app.get("/download/{filename}")
async def download_file(filename: str):
    path = OUTPUT_DIR / filename
    if not path.exists():
        return JSONResponse({"error": "File not found or expired"}, status_code=404)
    return FileResponse(path)

# Health
@app.get("/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
