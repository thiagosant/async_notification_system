# 📌 Sistema de Notificação Assíncrono

Este projeto implementa um sistema de notificação **assíncrono** utilizando **Python**, **RabbitMQ** e **Docker**. Ele foi projetado para receber, processar e gerenciar o estado de notificações de forma **desacoplada** e **escalável**.

---

## 🚀 Visão Geral
O sistema é composto por um **serviço consumidor em Python** que escuta uma fila no **RabbitMQ**. Ao receber uma mensagem, o serviço a processa, simula o envio de uma notificação e atualiza o estado da mesma.

A aplicação é totalmente **containerizada**, facilitando a configuração e a execução do ambiente.

---

## ✨ Funcionalidades
- **Processamento Assíncrono** → Utiliza RabbitMQ como message broker para lidar com as notificações.
- **Gerenciamento de Estado** → Mantém o controle do estado de cada notificação (`PENDING`, `SENT`, `FAILED`).
- **Containerização** → Ambiente configurado com Docker e Docker Compose.
- **Logging Estruturado** → Gera logs detalhados para monitoramento e depuração.
- **Testes Unitários** → Escritos com `pytest` para garantir qualidade.

---

## 🛠️ Pré-requisitos
Antes de começar, certifique-se de ter as seguintes ferramentas instaladas:

- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)

---

## ▶️ Como Executar

### 1️⃣ Clone o Repositório
```bash
git clone https://github.com/thiagosant/async_notification_system.git
cd async_notification_system
```

### 2️⃣ Inicie os Contêineres
```bash
docker-compose up -d --build
```
Após a execução, você terá dois contêineres em execução:
- **notification_api** → Serviço consumidor em Python
- **rabbitmq_server** → Broker de mensagens RabbitMQ

### 3️⃣ Verifique os Logs (Opcional)
```bash
docker-compose logs -f app
```
Você deverá ver uma mensagem indicando que o consumidor está aguardando mensagens.

---

## 🧪 Executando os Testes
Os testes foram escritos com **pytest**. Para rodá-los dentro do contêiner:
```bash
docker-compose exec app pytest
```

---

## 📂 Estrutura do Projeto
```
.
├── app/                  # Código fonte da aplicação
│   ├── core/             # Configurações centrais, modelos e logging
│   ├── consumers/        # Lógica de consumo e tratamento de mensagens
│   ├── services/         # Serviços de negócio (RabbitMQ, estado)
│   └── main.py           # Ponto de entrada
├── logs/                 # Arquivos de log
├── tests/                # Testes unitários
├── docker-compose.yml    # Orquestração de contêineres
├── Dockerfile            # Imagem da aplicação
└── requirements.txt      # Dependências Python
```

---

## 🛑 Parando a Aplicação
Para parar e remover os contêineres:
```bash
docker-compose down
```