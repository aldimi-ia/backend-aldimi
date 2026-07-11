# -*- coding: utf-8 -*-
"""Cliente HTTP hacia el microservicio OCR (api/)."""
from __future__ import annotations

import os
from typing import Any

import httpx

OCR_SERVICE_URL = os.getenv("OCR_SERVICE_URL", "http://127.0.0.1:8000").rstrip("/")
OCR_TIMEOUT = float(os.getenv("OCR_TIMEOUT_SEC", "120"))


async def analyze_document(image_bytes: bytes, filename: str) -> dict[str, Any]:
    """Llama POST /ocr/process del servicio OCR. No persiste nada."""
    url = f"{OCR_SERVICE_URL}/ocr/process"
    async with httpx.AsyncClient(timeout=OCR_TIMEOUT) as client:
        try:
            resp = await client.post(
                url,
                files={"file": (filename or "documento.jpg", image_bytes, "image/jpeg")},
            )
        except httpx.ConnectError:
            raise RuntimeError(
                f"No se pudo conectar al servicio OCR en {OCR_SERVICE_URL}. "
                "Inicia: cd api && uvicorn server:app --port 8000"
            )
        except httpx.TimeoutException:
            raise RuntimeError("El servicio OCR tardo demasiado en responder.")

    if resp.status_code != 200:
        detail = resp.text[:300]
        raise RuntimeError(f"Error OCR ({resp.status_code}): {detail}")

    return resp.json()
