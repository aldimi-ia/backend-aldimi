from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from services.chat_service import ChatService

router = APIRouter()
chat_service = ChatService()


class ChatRequest(BaseModel):
    session_id: str = Field(..., example="sesion_prueba_1")
    message: str = Field(..., example="Hola, cuales son las preguntas frecuentes?")
    usuario_tipo: str = Field(
        ...,
        example="Voluntario",
        description="Roles validos: Voluntario, Padres de Familia, Administrador, Personal de apoyo",
    )
    usuario_nombre: str = Field(default="Voluntario ALDIMI")


@router.post("/api/chat")
async def interactuar_chat(request: ChatRequest):
    try:
        respuesta = chat_service.responder_con_contexto(
            session_id=request.session_id,
            mensaje_usuario=request.message,
            usuario_tipo=request.usuario_tipo,
            usuario_nombre=request.usuario_nombre,
        )
        return {"response": respuesta}
    except Exception as e:
        print(f"[ERROR] Error critico en el endpoint de chat: {e}")
        raise HTTPException(status_code=500, detail=f"Error interno del servidor: {str(e)}")


@router.get("/api/chat/sessions")
def listar_sesiones_chat(limit: int = 30):
    """Lista sesiones de chat guardadas en MongoDB."""
    try:
        return chat_service.listar_sesiones(limit=limit)
    except Exception as e:
        raise HTTPException(500, detail=str(e))


@router.get("/api/chat/history/{session_id}")
def historial_sesion(session_id: str):
    """Historial completo de una sesion de chat."""
    try:
        msgs = chat_service.obtener_historial_detallado(session_id)
        return {"session_id": session_id, "messages": msgs}
    except Exception as e:
        raise HTTPException(500, detail=str(e))
