import asyncio
import random
import json
from uuid import UUID
from loguru import logger
from aio_pika import IncomingMessage
from app.services.rabbitmq_service import RabbitMQService
from app.services import notification_state_service as state_service
from app.core import config
from app.core.models import RabbitMQMessage

async def on_entrada_message(message: IncomingMessage, rabbitmq_service: RabbitMQService):
    """Consumidor 1: Processador de Entrada."""
    async with message.process():
        try:
            data = json.loads(message.body.decode())
            msg_obj = RabbitMQMessage(**data)
            trace_id = msg_obj.traceId
            logger.info(f"[ENTRADA] Mensagem recebida com traceId: {trace_id}")

            # Simulação de falha aleatória (15%)
            if random.random() < 0.15:
                logger.warning(f"[ENTRADA] FALHA SIMULADA para traceId: {trace_id}")
                state_service.update_notification_status(trace_id, "FALHA_PROCESSAMENTO_INICIAL")
                await rabbitmq_service.publish_message(config.RETRY_QUEUE, msg_obj)
            else:
                await asyncio.sleep(random.uniform(1, 1.5)) # Simula processamento
                logger.info(f"[ENTRADA] SUCESSO no processamento para traceId: {trace_id}")
                state_service.update_notification_status(trace_id, "PROCESSADO_INTERMEDIARIO")
                await rabbitmq_service.publish_message(config.VALIDACAO_QUEUE, msg_obj)
        except Exception as e:
            logger.error(f"[ENTRADA] Erro inesperado: {e}", exc_info=True)

async def on_retry_message(message: IncomingMessage, rabbitmq_service: RabbitMQService):
    """Consumidor 2: Processador de Retries."""
    async with message.process():
        try:
            data = json.loads(message.body.decode())
            msg_obj = RabbitMQMessage(**data)
            trace_id = msg_obj.traceId
            logger.info(f"[RETRY] Mensagem recebida com traceId: {trace_id}")

            await asyncio.sleep(3) # Atraso antes do reprocessamento

            # Nova chance de falha (20%)
            if random.random() < 0.20:
                logger.error(f"[RETRY] FALHA FINAL no reprocessamento para traceId: {trace_id}")
                state_service.update_notification_status(trace_id, "FALHA_FINAL_REPROCESSAMENTO")
                await rabbitmq_service.publish_message(config.DLQ_QUEUE, msg_obj)
            else:
                logger.info(f"[RETRY] SUCESSO no reprocessamento para traceId: {trace_id}")
                state_service.update_notification_status(trace_id, "REPROCESSADO_COM_SUCESSO")
                await rabbitmq_service.publish_message(config.VALIDACAO_QUEUE, msg_obj)
        except Exception as e:
            logger.error(f"[RETRY] Erro inesperado: {e}", exc_info=True)

async def on_validacao_message(message: IncomingMessage, rabbitmq_service: RabbitMQService):
    """Consumidor 3: Processador de Validação/Envio Final."""
    async with message.process():
        try:
            data = json.loads(message.body.decode())
            msg_obj = RabbitMQMessage(**data)
            trace_id = msg_obj.traceId
            logger.info(f"[VALIDACAO] Mensagem recebida com traceId: {trace_id}")

            await asyncio.sleep(random.uniform(0.5, 1))

            # Chance de falha de envio (5%)
            if random.random() < 0.05:
                logger.error(f"[VALIDACAO] FALHA no envio final para traceId: {trace_id}")
                state_service.update_notification_status(trace_id, "FALHA_ENVIO_FINAL")
                await rabbitmq_service.publish_message(config.DLQ_QUEUE, msg_obj)
            else:
                logger.info(f"[VALIDACAO] SUCESSO no envio final para traceId: {trace_id}")
                state_service.update_notification_status(trace_id, "ENVIADO_SUCESSO")
        except Exception as e:
            logger.error(f"[VALIDACAO] Erro inesperado: {e}", exc_info=True)

async def on_dlq_message(message: IncomingMessage, rabbitmq_service: RabbitMQService):
    """Consumidor 4: Dead Letter Queue (DLQ)."""
    async with message.process():
        data = message.body.decode()
        logger.critical("="*50)
        logger.critical(f"[DLQ] MENSAGEM MORTA RECEBIDA:")
        logger.critical(f"Conteúdo: {data}")
        logger.critical("Esta mensagem não será mais processada.")
        logger.critical("="*50)
