from typing import Dict, Optional
from uuid import UUID
from loguru import logger
from app.core.models import NotificationStatus

# Armazenamento em memória para os status das notificações.
# A chave é o traceId (string) e o valor é um dicionário com os dados da notificação.
notification_store: Dict[str, Dict] = {}

def create_notification_entry(
    traceId: UUID, 
    mensagemId: UUID, 
    conteudoMensagem: str, 
    tipoNotificacao: str
) -> None:
    """Cria uma nova entrada para uma notificação no armazenamento em memória."""
    notification_store[str(traceId)] = {
        "traceId": traceId,
        "mensagemId": mensagemId,
        "conteudoMensagem": conteudoMensagem,
        "tipoNotificacao": tipoNotificacao,
        "status": "RECEBIDO"
    }
    logger.info(f"Nova notificação registrada com traceId: {traceId}")

def update_notification_status(traceId: UUID, status: str) -> None:
    """Atualiza o status de uma notificação existente."""
    trace_id_str = str(traceId)
    if trace_id_str in notification_store:
        notification_store[trace_id_str]["status"] = status
        logger.info(f"Status atualizado para {traceId}: {status}")
    else:
        logger.warning(f"traceId {traceId} não encontrado para atualização de status.")

def get_notification_status(traceId: UUID) -> Optional[NotificationStatus]:
    """Recupera o estado de uma notificação pelo seu traceId."""
    data = notification_store.get(str(traceId))
    if data:
        return NotificationStatus(**data)
    return None
