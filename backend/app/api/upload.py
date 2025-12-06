from fastapi import APIRouter, UploadFile, File, Form
import os, shutil
from app.ingestion.indexer import index_file
from app.utils.db import get_default_notebook_id

router = APIRouter()
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ---------------- Single File Upload ---------------- #

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    notebook_id: int | None = Form(None)
):
    nb_id = notebook_id or get_default_notebook_id()

    filepath = f"{UPLOAD_DIR}/{file.filename}"
    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return index_file(filepath, notebook_id=nb_id)



# ---------------- Multiple File Upload ---------------- #

@router.post("/upload/multiple")
async def upload_multiple_files(
    files: list[UploadFile] = File(...),
    notebook_id: int | None = Form(None)
):
    nb_id = notebook_id or get_default_notebook_id()
    results = []

    for file in files:
        filepath = f"{UPLOAD_DIR}/{file.filename}"
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        res = index_file(filepath, notebook_id=nb_id)
        results.append(res)

    return {"status": "completed", "uploaded": len(results), "results": results}
