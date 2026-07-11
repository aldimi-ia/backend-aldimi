# -*- coding: utf-8 -*-
"""Mapea respuesta OCR a formularios editables para validacion humana."""
from __future__ import annotations

import re
from datetime import date
from typing import Any


def _first(*values: str | None, default: str = "") -> str:
    for v in values:
        if v and str(v).strip():
            return str(v).strip()
    return default


def _parse_date(raw: str | None) -> str:
    if not raw:
        return date.today().isoformat()
    raw = raw.strip()
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"):
        try:
            from datetime import datetime
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    m = re.search(r"(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})", raw)
    if m:
        d, mo, y = m.groups()
        if len(y) == 2:
            y = "20" + y
        return f"{y}-{int(mo):02d}-{int(d):02d}"
    return date.today().isoformat()


def _split_nombre(full: str) -> tuple[str, str]:
    parts = full.strip().split()
    if len(parts) >= 2:
        return " ".join(parts[:2]), " ".join(parts[2:]) if len(parts) > 2 else parts[1]
    if parts:
        return parts[0], ""
    return "", ""


def map_ocr_to_form(ocr: dict[str, Any]) -> dict[str, Any]:
    doc_type = ocr.get("document_type", "desconocido")
    fields = ocr.get("fields") or {}
    full_text = ocr.get("full_text") or ""

    if doc_type == "dni":
        num = _first(fields.get("numero_dni"), fields.get("cui"))
        nombres_raw = ""
        apellidos_raw = ""
        if fields.get("posibles_nombres"):
            nombres_raw = fields["posibles_nombres"][0]
            n, a = _split_nombre(nombres_raw)
            nombres_raw, apellidos_raw = n, a
        fechas = fields.get("fechas_detectadas") or []
        fnac = _parse_date(fechas[0] if fechas else None)
        return {
            "document_type": "dni",
            "form": {
                "num_dni": num,
                "nombres": nombres_raw,
                "apellidos": apellidos_raw,
                "fecha_nacimiento": fnac,
                "direccion": "",
            },
        }

    if doc_type == "receta":
        meds = fields.get("medicamentos") or []
        freqs = fields.get("frecuencias") or []
        dosis = fields.get("dosis_detectadas") or []
        return {
            "document_type": "receta",
            "form": {
                "paciente_nombre": _first(fields.get("posible_paciente")),
                "medicamento": meds[0] if meds else "",
                "dosis": dosis[0] if dosis else "",
                "frecuencia": freqs[0] if freqs else "",
                "fecha_emision": _parse_date(fields.get("fecha")),
                "indicaciones": full_text[:500],
            },
        }

    if doc_type == "boleta":
        articulos = fields.get("articulos") or []
        bien = ""
        cantidad = 1
        if articulos:
            a0 = articulos[0]
            bien = _first(a0.get("descripcion"), a0.get("unidad"))
            try:
                cantidad = int(a0.get("cantidad", 1))
            except (TypeError, ValueError):
                cantidad = 1
        return {
            "document_type": "donacion",
            "form": {
                "fecha_donacion": _parse_date(fields.get("fecha")),
                "monto": 0.0,
                "bien_donado": bien,
                "cantidad": cantidad,
                "donante_nombre": "",
            },
        }

    return {
        "document_type": "desconocido",
        "form": {},
    }
