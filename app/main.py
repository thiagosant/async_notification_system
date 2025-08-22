from fastapi import FastAPI, HTTPException
from uuid import UUID
from contextlib import asynccontextmanager
from loguru import logger

from app.core.models import (
    NotificationRequest,
    NotificationResponse,
    NotificationStatus,
    RabbitMQMessage,
)
from app.services import notification_state_service as state_service
from app.services.rabbitmq_service import rabbitmq_service
from app.consumers.message_handlers import (
    on_entrada_message,
    on_retry_message,
    on_validacao_message,
    on_dlq_message,
)
from app.core import config
from app.core.logging_config import setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Configura o logging na inicialização
    setup_logging()
    # Conecta ao RabbitMQ na inicialização
    await rabbitmq_service.connect()
    # Inicia os consumidores para cada fila
    await rabbitmq_service.consume(
        config.ENTRADA_QUEUE, lambda msg: on_entrada_message(msg, rabbitmq_service)
    )
    await rabbitmq_service.consume(
        config.RETRY_QUEUE, lambda msg: on_retry_message(msg, rabbitmq_service)
    )
    await rabbitmq_service.consume(
        config.VALIDACAO_QUEUE,
        lambda msg: on_validacao_message(msg, rabbitmq_service),
    )
    await rabbitmq_service.consume(
        config.DLQ_QUEUE, lambda msg: on_dlq_message(msg, rabbitmq_service)
    )
    yield
    # Fecha a conexão com o RabbitMQ no encerramento
    await rabbitmq_service.close()


app = FastAPI(
    title="Sistema de Notificação Assíncrono",
    description="API para envio e consulta de status de notificações com RabbitMQ.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.post("/api/notificar", response_model=NotificationResponse, status_code=202)
async def send_notification(
    request: NotificationRequest,
):
    """
    Recebe uma requisição de notificação, cria uma entrada de estado
    e publica a mensagem na fila de entrada do RabbitMQ.
    """
    trace_id = UUID(int=len(state_service.notification_store) + 1)
    
    state_service.create_notification_entry(
        traceId=trace_id,
        mensagemId=request.mensagemId,
        conteudoMensagem=request.conteudoMensagem,
        tipoNotificacao=request.tipoNotificacao.value,
    )

    message = RabbitMQMessage(
        traceId=trace_id,
        mensagemId=request.mensagemId,
        conteudoMensagem=request.conteudoMensagem,
        tipoNotificacao=request.tipoNotificacao,
    )

    await rabbitmq_service.publish_message(config.ENTRADA_QUEUE, message)

    logger.info(f"Notificação recebida e enfileirada com traceId: {trace_id}")

    return NotificationResponse(
        traceId=trace_id,
        mensagemId=request.mensagemId,
    )


@app.get(
    "/api/notificacao/status/{trace_id}",
    response_model=NotificationStatus,
)
async def get_notification_status(trace_id: UUID):
    """
    Consulta o status de uma notificação pelo seu traceId.
    """
    status = state_service.get_notification_status(trace_id)
    if not status:
        logger.warning(f"Tentativa de consulta por traceId não encontrado: {trace_id}")
        raise HTTPException(status_code=404, detail="Notificação não encontrada.")
    logger.info(f"Consulta de status para traceId: {trace_id}")
    return status


@app.get("/", summary="Health Check")
async def health_check():
    """
    Endpoint para verificar se a API está no ar.
    """
    return {"status": "ok"}
