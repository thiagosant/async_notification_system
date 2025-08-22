from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from uuid import UUID, uuid4
from enum import Enum

class NotificationType(str, Enum):
    """Enum para os tipos de notificação permitidos."""
    EMAIL = "EMAIL"
    SMS = "SMS"
    PUSH = "PUSH"

class NotificationRequest(BaseModel):
    """Payload para a requisição de envio de notificação."""
    mensagemId: Optional[UUID] = Field(default_factory=uuid4)
    conteudoMensagem: str
    tipoNotificacao: NotificationType

class NotificationResponse(BaseModel):
    """Resposta imediata após o recebimento da notificação."""
    traceId: UUID
    mensagemId: UUID
    status: str = "RECEBIDO"

class NotificationStatus(BaseModel):
    """Modelo para a consulta de status de uma notificação."""
    traceId: UUID
    mensagemId: UUID
    conteudoMensagem: str
    tipoNotificacao: NotificationType
    status: str

class RabbitMQMessage(BaseModel):
    """Estrutura da mensagem que será publicada no RabbitMQ."""
    traceId: UUID
    mensagemId: UUID
    conteudoMensagem: str
    tipoNotificacao: NotificationType
