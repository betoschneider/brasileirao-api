import pandas as pd
import requests
import sqlite3
from datetime import datetime, timedelta

# Configurações
DB_NAME = "brasileirao.db"
CSV_HISTORICO = 'br-historico-2022-2024.csv'
CSV_VALORES = 'valor-time-titular.csv'
URL_API = "https://service.ig.com.br/football_ig/campeonatos/10/fases/768"

# 1. Carregar histórico e base de valores
df_historico = pd.read_csv(CSV_HISTORICO)
df_valores = pd.read_csv(CSV_VALORES)

# Ajustar datas vindas da planilha (Excel Serial Date)
def excel_date_to_str(serial):
    try:
        # Excel considera 1900-01-01 como 1, mas tem um bug com o ano bissexto de 1900
        # Para datas modernas, subtrair 2 dias resolve a maioria das discrepâncias de conversão direta
        date = datetime(1899, 12, 30) + timedelta(days=int(serial))
        return date.strftime('%Y-%m-%d')
    except:
        return str(serial)

df_historico['data_realizacao'] = df_historico['data_realizacao'].apply(excel_date_to_str)

# 2. Obter e Processar dados da API (2025)
response = requests.get(URL_API)
data_api = response.json()

partidas_2025 = []
edicao_info = data_api['edicao']
campeonato_info = data_api['campeonato']
temporada_2025 = int(edicao_info['temporada'])

for rodada_nome, lista_partidas in data_api['partidas'].items():
    for p in lista_partidas:
        rodada_num = int(''.join(filter(str.isdigit, rodada_nome)))
        partidas_2025.append({
            'rodada': rodada_nome,
            'partida_id': p['partida_id'],
            'placar': p['placar'],
            'placar_mandante': p['placar_mandante'],
            'placar_visitante': p['placar_visitante'],
            'status': p['status'],
            'data_realizacao': p.get('data_realizacao_iso')[:10] if p.get('data_realizacao_iso') else None,
            'edicao.edicao_id': edicao_info['edicao_id'],
            'edicao.temporada': temporada_2025,
            'edicao.nome_popular': edicao_info['nome_popular'],
            'campeonato.campeonato_id': campeonato_info['campeonato_id'],
            'campeonato.nome': campeonato_info['nome'],
            'campeonato.slug': campeonato_info['slug'],
            'time_mandante.time_id': p['time_mandante']['time_id'],
            'time_mandante.nome_popular': p['time_mandante']['nome_popular'],
            'time_mandante.sigla': p['time_mandante']['sigla'],
            'time_mandante.escudo': p['time_mandante']['escudo'],
            'time_visitante.time_id': p['time_visitante']['time_id'],
            'time_visitante.nome_popular': p['time_visitante']['nome_popular'],
            'time_visitante.sigla': p['time_visitante']['sigla'],
            'time_visitante.escudo': p['time_visitante']['escudo'],
            'estadio.estadio_id': p['estadio']['estadio_id'] if p.get('estadio') else None,
            'estadio.nome_popular': p['estadio']['nome_popular'] if p.get('estadio') else None,
            'rodada_num': rodada_num
        })

df_2025 = pd.DataFrame(partidas_2025)

# 3. Join por TIME e ANO (Temporada)
# Garantir que a coluna 'ano' no CSV de valores seja inteira
df_valores['ano'] = df_valores['ano'].astype(int)

# Join para Mandante
df_2025 = pd.merge(
    df_2025, 
    df_valores, 
    left_on=['time_mandante.nome_popular', 'edicao.temporada'], 
    right_on=['time', 'ano'], 
    how='left'
)
df_2025 = df_2025.rename(columns={'time.valor': 'time_mandante.valor'}).drop(columns=['time', 'ano'])

# Join para Visitante
df_2025 = pd.merge(
    df_2025, 
    df_valores, 
    left_on=['time_visitante.nome_popular', 'edicao.temporada'], 
    right_on=['time', 'ano'], 
    how='left'
)
df_2025 = df_2025.rename(columns={'time.valor': 'time_visitante.valor'}).drop(columns=['time', 'ano'])

# 4. Alinhamento de colunas e unificação
# Reordenar para bater com o histórico original
df_2025 = df_2025[df_historico.columns]
df_final = pd.concat([df_historico, df_2025], ignore_index=True)

# 5. Gravação no SQLite
conn = sqlite3.connect(DB_NAME)
try:
    df_final.to_sql('partidas', conn, if_exists='replace', index=False)
    print(f"Sucesso! Banco '{DB_NAME}' atualizado com {len(df_final)} partidas.")
    print("Join realizado utilizando NOME DO TIME e ANO DO CAMPEONATO.")
except Exception as e:
    print(f"Erro ao salvar no banco: {e}")
finally:
    conn.close()