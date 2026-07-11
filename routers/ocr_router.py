# -*- coding: utf-8 -*-
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from services.ocr_mapper import map_ocr_to_form
from services.ocr_service import analyze_document

router = APIRouter(prefix="/api/ocr", tags=["OCR"])

MAX_MB = 15


@router.post("/analyze")
async def analyze_document_for_review(file: UploadFile = File(...)):
    """
    Sube imagen -> OCR -> devuelve campos SUGERIDOS para revision humana.
    NO guarda en base de datos.
    """
    data = await file.read()
    if not data:
        raise HTTPException(400, "Archivo vacio.")
    if len(data) > MAX_MB * 1024 * 1024:
        raise HTTPException(413, f"Maximo {MAX_MB} MB.")

    try:
        ocr = await analyze_document(data, file.filename or "doc.jpg")
    except RuntimeError as e:
        raise HTTPException(503, str(e))

    mapped = map_ocr_to_form(ocr)
    return {
        "status": "pending_review",
        "message": "Revise y corrija los campos antes de confirmar el registro.",
        "ocr_raw": {
            "document_type": ocr.get("document_type"),
            "document_confidence": ocr.get("document_confidence"),
            "full_text": ocr.get("full_text"),
            "regions_count": len(ocr.get("regions") or []),
            "processing_ms": ocr.get("processing_ms"),
        },
        "suggested_type": mapped["document_type"],
        "form": mapped["form"],
    }


class OcrHealth(BaseModel):
    ocr_service_url: str
    reachable: bool
    detail: str = ""


@router.get("/health", response_model=OcrHealth)
async def ocr_health():
    import os
    import httpx
    url = os.getenv("OCR_SERVICE_URL", "http://127.0.0.1:8000").rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{url}/health")
        ok = r.status_code == 200
        return OcrHealth(ocr_service_url=url, reachable=ok, detail=r.json() if ok else r.text[:100])
    except Exception as e:
        return OcrHealth(ocr_service_url=url, reachable=False, detail=str(e))
