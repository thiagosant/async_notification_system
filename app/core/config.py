import os

# Nome do desenvolvedor para criar filas únicas. Altere para o seu nome.
DEVELOPER_NAME = "thiago_melo" 

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost/")

# Nomes das filas (simplificados para o ambiente Docker)
ENTRADA_QUEUE = "fila.notificacao.entrada"
RETRY_QUEUE = "fila.notificacao.retry"
VALIDACAO_QUEUE = "fila.notificacao.validacao"
DLQ_QUEUE = "fila.notificacao.dlq"
