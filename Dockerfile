# Use a imagem oficial do uv
FROM astral-sh/uv:python3.12-bookworm-slim

# Define o diretório de trabalho
WORKDIR /app

# Copia os arquivos de dependências
COPY pyproject.toml uv.lock ./

# Instala as dependências usando o uv
RUN uv sync --frozen --no-cache

# Copia o restante do código e o banco de dados
COPY . .

# Expõe a porta que a aplicação vai rodar dentro do container
EXPOSE 8080

# Comando para rodar a aplicação
CMD ["uv", "run", "python", "main.py"]
