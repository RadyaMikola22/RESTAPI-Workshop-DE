from fastapi import FastAPI, UploadFile, File, Form, Query
from google.cloud import storage
from typing import List, Optional

import os, math

# Inisialisasi FastAPI
app = <ISI Module yang sesuai>(
    title="<ISI Nama Judul API nya BEBAS>",
    description="API untuk akses ke bucket Google Cloud Storage",
    version="1.0.0"
)

# Kredensial GCS
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "<ISI Nama File JSON Credential GCS>"

# Init client
client = <ISI Module yang sesuai>.Client()
bucket = client.bucket("<ISI Nama Bucket GCS>")

# Endpoint untuk mengupload file
@app.post(
    "<ISI Endpoint Upload File>",
    summary="Upload file ke GCS",
    description="Mengupload satu atau lebih file ke bucket GCS. "
                "Jika `folder_name` diberikan, file akan disimpan di dalam folder tersebut. "
                "Jika tidak, file langsung tersimpan di root bucket."
)
async def upload_file(
    files: List[UploadFile] = File(..., description="File yang ingin diupload"),
    folder_name: Optional[str] = Form(
        None,
        description="(Optional) Nama folder tujuan di GCS.\n"
                    "Contoh: `Backlog`\n"
                    "Contoh: `Backlog/ImageName`",
        example=["Backlog", "Backlog/ImageName"]
    )
):
    uploaded_files = []

    for file in files:
        if folder_name:
            blob_name = f"{folder_name}/{file.filename}"
        else:
            blob_name = f"{file.filename}"
        
        blob = bucket.blob(blob_name)
        blob.upload_from_file(file.file, content_type=file.content_type)

        uploaded_files.append(blob_name)

    return {
        "status": "success",
        "uploaded_files": uploaded_files
    }

# Endpoint untuk mendapatkan list folder dan file di bucket GCS
@app.get(
    "<ISI Endpoint List File>", 
    summary="List file dalam bucket",
    description=(
        "Mengembalikan daftar file yang ada di bucket GCS dengan pagination.\n\n"
        "- `page`: nomor halaman (default: 1)\n"
        "- `page_size`: jumlah file per halaman (default: 10)"     
    )
)
async def list_all_files(
    folder: str = Query(..., description="Nama folder yang ingin di cari", example="Workshop"),
    page: int = Query(1, description="Nomor halaman yang ingin ditampilkan", example=1),
    page_size: int = Query(10, description="Jumlah file per halaman", example=10)
):
    prefix = f"{folder}/"
    blobs = client.list_blobs(bucket.name, prefix=prefix)
    all_files = [
        blob.name for blob in blobs 
        if not blob.name.endswith("/")
    ]

    total_files = len(all_files)
    total_pages = math.ceil(total_files / page_size)

    start = (page - 1) * page_size
    end = start + page_size

    files = all_files[start:end]

    return {
        "page": page,
        "files_per_page": page_size,
        "total_pages": total_pages,
        "total_files": len(all_files),
        "files": files
    }
