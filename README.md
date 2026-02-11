# Brasileirão API ⚽🇧🇷

Uma API robusta desenvolvida com **FastAPI** para consultar dados históricos e atuais do Campeonato Brasileiro. O projeto unifica dados de planilhas CSV com informações em tempo real via API, armazenando tudo em um banco de dados SQLite otimizado.

## 🚀 Tecnologias Utilizadas

- **FastAPI**: Framwork web de alta performance.
- **SQLAlchemy**: ORM para interação com o banco de dados.
- **Pandas**: Processamento e unificação de dados (CSV + API).
- **SQLite**: Banco de dados leve e eficiente.
- **Docker & Docker Compose**: Containerização completa do ambiente.
- **UV**: Gerenciador de pacotes extremamente rápido para Python.

## 📋 Funcionalidades

A API oferece os seguintes endpoints:

- `GET /temporadas/min`: Retorna o primeiro ano registrado no histórico.
- `GET /temporadas/max`: Retorna o ano da temporada mais recente.
- `GET /partidas/ano/{ano}`: Lista todas as partidas de um ano específico.
- `GET /partidas/time/{time}/{ano}`: Busca partidas de um time específico (mandante ou visitante) em um determinado ano.

## 🛠️ Como Iniciar

### Pré-requisitos
- Docker e Docker Compose instalados.
- (Opcional) [UV](https://github.com/astral-sh/uv) instalado se preferir rodar localmente sem Docker.

### Executando com Docker (Recomendado)

1. **Suba o container:**
   ```bash
   docker-compose up --build -d
   ```
2. **Acesse a API:**
   A API estará disponível em `http://localhost:8085`.

### Executando Localmente

1. **Instale as dependências:**
   ```bash
   uv sync
   ```
2. **Prepare o banco de dados:**
   ```bash
   uv run python startDB.py
   ```
3. **Inicie o servidor:**
   ```bash
   uv run python main.py
   ```
   A API estará disponível em `http://localhost:8080`.

## 📖 Documentação

O FastAPI gera automaticamente documentações interativas que podem ser acessadas em:
- **Swagger UI**: `http://localhost:8085/docs`
- **ReDoc**: `http://localhost:8085/redoc`

## 📂 Estrutura do Projeto

- `main.py`: Código fonte da API e definições de endpoints.
- `startDB.py`: Script de ETL para carregar CSVs e dados da API externa para o SQLite.
- `brasileirao.db`: Banco de dados SQLite.
- `br-historico-2022-2024.csv` & `valor-time-titular.csv`: Base de dados inicial.
- `Dockerfile` & `docker-compose.yml`: Configurações de containerização.

---
Desenvolvido para facilitar o acesso a dados estruturados do futebol brasileiro. 🏟️
