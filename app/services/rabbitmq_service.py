import aio_pika
import asyncio
import json
from loguru import logger
from app.core import config
from app.core.models import RabbitMQMessage

class RabbitMQService:
    """Classe que gerencia a conexão, publicação e consumo de mensagens do RabbitMQ."""
    def __init__(self, amqp_url: str):
        self.amqp_url = amqp_url
        self.connection = None
        self.channel = None

    async def connect(self):
        """Estabelece a conexão e o canal com o RabbitMQ, com múltiplas tentativas."""
        retries = 5
        delay = 5  # segundos
        for i in range(retries):
            try:
                self.connection = await aio_pika.connect_robust(self.amqp_url)
                self.channel = await self.connection.channel()
                logger.info("Conexão com RabbitMQ estabelecida com sucesso.")
                # Garante que todas as filas existem
                await self.declare_queues()
                return  # Sai da função se a conexão for bem-sucedida
            except aio_pika.exceptions.AMQPConnectionError as e:
                logger.error(f"Erro ao conectar com RabbitMQ: {e}")
                if i < retries - 1:
                    logger.warning(f"Tentando novamente em {delay} segundos... ({i+1}/{retries})")
                    await asyncio.sleep(delay)
                else:
                    logger.critical("Não foi possível conectar ao RabbitMQ após várias tentativas.")
                    raise

    async def declare_queues(self):
        """Declara todas as filas necessárias para a aplicação."""
        if not self.channel:
            logger.error("Não é possível declarar filas, o canal não está disponível.")
            return
        queues_to_declare = [
            config.ENTRADA_QUEUE,
            config.RETRY_QUEUE,
            config.VALIDACAO_QUEUE,
            config.DLQ_QUEUE
        ]
        for queue_name in queues_to_declare:
            await self.channel.declare_queue(queue_name, durable=True)
        logger.info("Filas declaradas com sucesso.")

    async def publish_message(self, queue_name: str, message: RabbitMQMessage):
        """Publica uma mensagem em uma fila específica."""
        if not self.channel:
            logger.error("Erro: Canal do RabbitMQ não está disponível para publicação.")
            return
            
        body = message.model_dump_json().encode()
        
        await self.channel.default_exchange.publish(
            aio_pika.Message(body=body, delivery_mode=aio_pika.DeliveryMode.PERSISTENT),
            routing_key=queue_name,
        )
        logger.info(f"Mensagem publicada na fila {queue_name} com traceId: {message.traceId}")

    async def consume(self, queue_name: str, callback):
        """Inicia o consumo de mensagens de uma fila."""
        if not self.channel:
            logger.error(f"Não foi possível iniciar o consumidor para a fila {queue_name}. Canal não disponível.")
            return
        queue = await self.channel.get_queue(queue_name)
        await queue.consume(callback)
        logger.info(f"Consumidor iniciado para a fila: {queue_name}")

    async def close(self):
        """Fecha a conexão com o RabbitMQ."""
        if self.channel:
            await self.channel.close()
        if self.connection:
            await self.connection.close()
        logger.info("Conexão com RabbitMQ fechada.")

# Instância global do serviço
rabbitmq_service = RabbitMQService(config.RABBITMQ_URL)
