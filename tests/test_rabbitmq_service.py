import pytest
import json
from uuid import uuid4
from unittest.mock import AsyncMock, patch

# Adiciona o diretório raiz ao path para encontrar os módulos da app
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.rabbitmq_service import RabbitMQService
from app.core.models import RabbitMQMessage, NotificationType
from app.core import config
import aio_pika

@pytest.mark.asyncio
async def test_publish_message():
    """
    Testa a função de publicação de mensagem, mockando a biblioteca aio_pika
    para garantir que a lógica de negócio está correta sem depender de uma
    conexão real com o RabbitMQ.
    """
    # 1. Setup
    service = RabbitMQService(amqp_url="amqp://guest:guest@localhost/")
    
    # Mock do canal e do exchange
    mock_channel = AsyncMock()
    mock_exchange = AsyncMock()
    mock_channel.default_exchange = mock_exchange
    service.channel = mock_channel

    # Dados da mensagem de teste
    test_message = RabbitMQMessage(
        traceId=uuid4(),
        mensagemId=uuid4(),
        conteudoMensagem="Teste de conteúdo",
        tipoNotificacao=NotificationType.EMAIL
    )
    target_queue = config.ENTRADA_QUEUE

    # 2. Execução
    await service.publish_message(queue_name=target_queue, message=test_message)

    # 3. Verificação (Assert)
    # Verifica se o método de publicação do exchange foi chamado uma vez
    mock_exchange.publish.assert_called_once()
    
    # Captura os argumentos com os quais a função foi chamada
    call_args, call_kwargs = mock_exchange.publish.call_args
    
    # Verifica o routing_key (nome da fila)
    assert call_kwargs['routing_key'] == target_queue
    
    # Verifica o corpo da mensagem
    published_message_obj = call_args[0]
    assert isinstance(published_message_obj, aio_pika.Message)
    
    # Decodifica o corpo da mensagem e compara com o original
    body_content = json.loads(published_message_obj.body.decode())
    assert body_content['traceId'] == str(test_message.traceId)
    assert body_content['conteudoMensagem'] == test_message.conteudoMensagem
    
    # Verifica se o modo de entrega é persistente
    assert published_message_obj.delivery_mode == aio_pika.DeliveryMode.PERSISTENT
