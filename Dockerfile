# Use uma imagem base do Python oficial
FROM python:3.13-slim

# Defina o diretório de trabalho dentro do container
WORKDIR /app

# Copie o arquivo de dependências para o diretório de trabalho
COPY ./requirements.txt .

# Instale as dependências
RUN pip install --no-cache-dir -r requirements.txt

# Copie o restante do código da sua aplicação
COPY ./app /app/app

# Crie o diretório de logs e dê permissão
RUN mkdir -p /app/logs && chmod -R 755 /app/logs

# Exponha a porta em que a aplicação irá rodar
EXPOSE 9000

# Comando para iniciar a aplicação usando Uvicorn
# O host 0.0.0.0 torna a aplicação acessível de fora do container
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "9000"]
