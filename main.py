from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, Text, Float, String, select, func
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel, ConfigDict
from typing import List, Optional

# Database Setup
DATABASE_URL = "sqlite:///./brasileirao.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# SQLAlchemy Model
class Partida(Base):
    __tablename__ = "partidas"
    
    # Primary key is needed for SQLAlchemy
    partida_id = Column(Integer, primary_key=True, index=True)
    rodada = Column(Text)
    placar = Column(Text)
    placar_mandante = Column(Integer)
    placar_visitante = Column(Integer)
    status = Column(Text)
    data_realizacao = Column(Text)
    edicao_id = Column("edicao.edicao_id", Float)
    temporada = Column("edicao.temporada", Integer)
    edicao_nome_popular = Column("edicao.nome_popular", Text)
    campeonato_id = Column("campeonato.campeonato_id", Integer)
    campeonato_nome = Column("campeonato.nome", Text)
    campeonato_slug = Column("campeonato.slug", Text)
    time_mandante_id = Column("time_mandante.time_id", Float)
    time_mandante_nome_popular = Column("time_mandante.nome_popular", Text)
    time_mandante_sigla = Column("time_mandante.sigla", Text)
    time_mandante_escudo = Column("time_mandante.escudo", Text)
    time_visitante_id = Column("time_visitante.time_id", Float)
    time_visitante_nome_popular = Column("time_visitante.nome_popular", Text)
    time_visitante_sigla = Column("time_visitante.sigla", Text)
    time_visitante_escudo = Column("time_visitante.escudo", Text)
    estadio_id = Column("estadio.estadio_id", Float)
    estadio_nome_popular = Column("estadio.nome_popular", Text)
    rodada_num = Column(Integer)
    time_mandante_valor = Column("time_mandante.valor", Integer)
    time_visitante_valor = Column("time_visitante.valor", Integer)

# Pydantic Schema for Response
class PartidaSchema(BaseModel):
    partida_id: int
    rodada: Optional[str]
    placar: Optional[str]
    placar_mandante: Optional[int]
    placar_visitante: Optional[int]
    status: Optional[str]
    data_realizacao: Optional[str]
    temporada: int
    time_mandante_nome_popular: str
    time_visitante_nome_popular: str
    estadio_nome_popular: Optional[str]

    model_config = ConfigDict(from_attributes=True)

# FastAPI App
app = FastAPI(title="Brasileirão API")

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/temporadas/min", tags=["Campeonato"])
def get_oldest_year(db: Session = Depends(get_db)):
    result = db.query(func.min(Partida.temporada)).scalar()
    return {"ano": result}

@app.get("/temporadas/max", tags=["Campeonato"])
def get_newest_year(db: Session = Depends(get_db)):
    result = db.query(func.max(Partida.temporada)).scalar()
    return {"ano": result}

@app.get("/partidas/ano/{ano}", response_model=List[PartidaSchema], tags=["Partidas"])
def get_matches_by_year(ano: int, db: Session = Depends(get_db)):
    matches = db.query(Partida).filter(Partida.temporada == ano).all()
    if not matches:
        raise HTTPException(status_code=404, detail=f"Nenhuma partida encontrada para o ano {ano}")
    return matches

@app.get("/partidas/time/{time}/{ano}", response_model=List[PartidaSchema], tags=["Partidas"])
def get_matches_by_team_and_year(time: str, ano: int, db: Session = Depends(get_db)):
    # Buscamos o time tanto como mandante quanto como visitante
    matches = db.query(Partida).filter(
        Partida.temporada == ano,
        (
            (Partida.time_mandante_nome_popular.ilike(f"%{time}%")) | 
            (Partida.time_mandante_sigla.ilike(time)) |
            (Partida.time_visitante_nome_popular.ilike(f"%{time}%")) | 
            (Partida.time_visitante_sigla.ilike(time))
        )
    ).all()
    
    if not matches:
        raise HTTPException(status_code=404, detail=f"Nenhuma partida encontrada para o time '{time}' no ano {ano}")
    return matches

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
