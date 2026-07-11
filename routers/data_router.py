# -*- coding: utf-8 -*-
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from datetime import date
from typing import Optional
from psycopg2.extras import RealDictCursor
from config.db import get_postgres_conn
from services.sentiment_service import SentimentService

router = APIRouter(
    prefix="/api/data",
    tags=["Gestion de Datos y NLP"]
)

sentiment_service = SentimentService()


class DniRequest(BaseModel):
    num_dni: str
    nombres: str
    apellidos: str
    fecha_nacimiento: date
    direccion: str
    texto_ocr: Optional[str] = None
    validado_por: Optional[str] = None


class DonacionRequest(BaseModel):
    fecha_donacion: date
    monto: float
    bien_donado: str
    cantidad: int
    donante_nombre: str
    texto_ocr: Optional[str] = None
    validado_por: Optional[str] = None


class RecetaRequest(BaseModel):
    paciente_nombre: str
    medicamento: str
    dosis: str
    frecuencia: str
    fecha_emision: date
    indicaciones: str
    texto_ocr: Optional[str] = None
    validado_por: Optional[str] = None


class ReporteRequest(BaseModel):
    paciente_nombre: str
    texto_reporte: str
    fecha_reporte: date
    validado_por: Optional[str] = None


def _rows(query: str, params=None):
    conn = get_postgres_conn()
    if not conn:
        raise HTTPException(500, "Error de conexion con PostgreSQL.")
    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute(query, params or ())
        rows = cur.fetchall()
        cur.close()
        out = []
        for r in rows:
            item = dict(r)
            for k, v in item.items():
                if hasattr(v, "isoformat"):
                    item[k] = v.isoformat()
            out.append(item)
        return out
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# GET — consultar registros guardados
# ---------------------------------------------------------------------------

@router.get("/resumen")
def resumen_datos():
    conn = get_postgres_conn()
    if not conn:
        raise HTTPException(500, "Error de conexion con PostgreSQL.")
    try:
        cur = conn.cursor()
        counts = {}
        for table, key in [
            ("dni_master", "dni"),
            ("recetas_medicas", "recetas"),
            ("control_donaciones", "donaciones"),
            ("reportes_evolucion", "reportes"),
        ]:
            cur.execute(f"SELECT COUNT(*) FROM {table}")
            counts[key] = cur.fetchone()[0]
        cur.close()
        return counts
    finally:
        conn.close()


@router.get("/dni")
def listar_dni(limit: int = 50):
    return _rows(
        """SELECT num_dni, nombres, apellidos, fecha_nacimiento, direccion,
                  texto_ocr, validado_por, created_at
           FROM dni_master ORDER BY created_at DESC LIMIT %s""",
        (limit,),
    )


@router.get("/recetas")
def listar_recetas(limit: int = 50):
    return _rows(
        """SELECT id, paciente_nombre, medicamento, dosis, frecuencia,
                  fecha_emision, indicaciones, texto_ocr, validado_por, created_at
           FROM recetas_medicas ORDER BY created_at DESC LIMIT %s""",
        (limit,),
    )


@router.get("/donaciones")
def listar_donaciones(limit: int = 50):
    return _rows(
        """SELECT id, fecha_donacion, monto, bien_donado, cantidad,
                  donante_nombre, texto_ocr, validado_por, created_at
           FROM control_donaciones ORDER BY created_at DESC LIMIT %s""",
        (limit,),
    )


@router.get("/reportes")
def listar_reportes(limit: int = 50):
    return _rows(
        """SELECT id, paciente_nombre, texto_reporte, fecha_reporte,
                  sentimiento_predicho, nivel_criticidad, validado_por, created_at
           FROM reportes_evolucion ORDER BY created_at DESC LIMIT %s""",
        (limit,),
    )


# ---------------------------------------------------------------------------
# POST — registro (solo tras validacion humana en frontend)
# ---------------------------------------------------------------------------

@router.post("/dni")
def registrar_dni(data: DniRequest):
    conn = get_postgres_conn()
    if not conn:
        raise HTTPException(500, "Error de conexion con la base de datos.")
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO dni_master
                (num_dni, nombres, apellidos, fecha_nacimiento, direccion, texto_ocr, validado_por)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (num_dni) DO UPDATE SET
                nombres = EXCLUDED.nombres,
                apellidos = EXCLUDED.apellidos,
                fecha_nacimiento = EXCLUDED.fecha_nacimiento,
                direccion = EXCLUDED.direccion,
                texto_ocr = EXCLUDED.texto_ocr,
                validado_por = EXCLUDED.validado_por;
            """,
            (
                data.num_dni, data.nombres, data.apellidos, data.fecha_nacimiento,
                data.direccion, data.texto_ocr, data.validado_por,
            ),
        )
        conn.commit()
        cur.close()
        return {"status": "success", "message": "DNI registrado tras validacion humana."}
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, detail=str(e))
    finally:
        conn.close()


@router.post("/donacion")
def registrar_donacion(data: DonacionRequest):
    conn = get_postgres_conn()
    if not conn:
        raise HTTPException(500, "Error de conexion con la base de datos.")
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO control_donaciones
                (fecha_donacion, monto, bien_donado, cantidad, donante_nombre, texto_ocr, validado_por)
            VALUES (%s, %s, %s, %s, %s, %s, %s);
            """,
            (
                data.fecha_donacion, data.monto, data.bien_donado, data.cantidad,
                data.donante_nombre, data.texto_ocr, data.validado_por,
            ),
        )
        conn.commit()
        cur.close()
        return {"status": "success", "message": "Donacion registrada tras validacion humana."}
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, detail=str(e))
    finally:
        conn.close()


@router.post("/receta")
def registrar_receta(data: RecetaRequest):
    conn = get_postgres_conn()
    if not conn:
        raise HTTPException(500, "Error de conexion con la base de datos.")
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO recetas_medicas
                (paciente_nombre, medicamento, dosis, frecuencia, fecha_emision,
                 indicaciones, texto_ocr, validado_por)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
            """,
            (
                data.paciente_nombre, data.medicamento, data.dosis, data.frecuencia,
                data.fecha_emision, data.indicaciones, data.texto_ocr, data.validado_por,
            ),
        )
        conn.commit()
        cur.close()
        return {"status": "success", "message": "Receta registrada tras validacion humana."}
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, detail=str(e))
    finally:
        conn.close()


@router.post("/reporte/preview")
def preview_reporte_nlp(data: ReporteRequest):
    if not data.texto_reporte.strip():
        raise HTTPException(400, "El texto del reporte no puede estar vacio.")
    analisis_ia = sentiment_service.analizar_reporte(data.texto_reporte)
    return {
        "status": "preview",
        "analisis_nlp": {
            "sentimiento_detectado": analisis_ia.get("sentimiento", "Neutral"),
            "nivel_criticidad": analisis_ia.get("criticidad", 3),
        },
    }


@router.post("/reporte")
def registrar_reporte_con_nlp(data: ReporteRequest):
    if not data.texto_reporte.strip():
        raise HTTPException(400, "El texto del reporte no puede estar vacio.")

    analisis_ia = sentiment_service.analizar_reporte(data.texto_reporte)
    sentimiento = analisis_ia.get("sentimiento", "Neutral")
    criticidad = analisis_ia.get("criticidad", 3)

    conn = get_postgres_conn()
    if not conn:
        raise HTTPException(500, "Error al conectar con PostgreSQL.")
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO reportes_evolucion
                (paciente_nombre, texto_reporte, fecha_reporte,
                 sentimiento_predicho, nivel_criticidad, validado_por)
            VALUES (%s, %s, %s, %s, %s, %s);
            """,
            (
                data.paciente_nombre, data.texto_reporte, data.fecha_reporte,
                sentimiento, criticidad, data.validado_por,
            ),
        )
        conn.commit()
        cur.close()
        return {
            "status": "success",
            "message": "Reporte guardado tras validacion humana.",
            "analisis_nlp": {
                "sentimiento_detectado": sentimiento,
                "nivel_criticidad": criticidad,
            },
        }
    except Exception as e:
        conn.rollback()
        raise HTTPException(400, detail=str(e))
    finally:
        conn.close()
