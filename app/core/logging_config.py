import sys
from loguru import logger

def setup_logging():
    """
    Configura o sistema de logging com a biblioteca Loguru.
    - Remove handlers padrão para evitar duplicidade.
    - Adiciona um handler para o console com nível 'INFO' e cores.
    - Adiciona um handler para arquivos com rotação (novo arquivo a cada 10 MB),
      retenção de 7 dias e nível 'DEBUG'.
    """
    logger.remove()
    logger.add(
        sys.stdout,
        colorize=True,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO"
    )
    logger.add(
        "logs/app_{time}.log",
        rotation="10 MB",
        retention="7 days",
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
    )
    logger.info("Sistema de log configurado com sucesso.")

