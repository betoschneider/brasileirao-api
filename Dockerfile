# Estágio de construção para pegar o uv
FROM ghcr.io/astral-sh/uv:latest AS uv_bin

# Imagem final baseada em Python slim
FROM python:3.12-slim-bookworm

# Copia o binário do uv para a imagem final
COPY --from=uv_bin /uv /uvx /bin/

# Define o diretório de trabalho
WORKDIR /app

# Copia os arquivos de dependências
COPY pyproject.toml uv.lock ./

# Instala as dependências usando o uv
# O --frozen garante que o uv use exatamente o que está no uv.lock
RUN uv sync --frozen --no-cache

# Copia o restante do código e o banco de dados
COPY . .

# Expõe a porta que a aplicação vai rodar dentro do container
EXPOSE 8080

# Comando para rodar a aplicação
CMD ["uv", "run", "python", "main.py"]
