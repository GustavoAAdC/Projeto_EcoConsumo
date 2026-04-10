# database.py — Conexão com o banco de dados

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Monta a URL de conexão com as variáveis do .env
DATABASE_URL = (
    f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}/{os.getenv('DB_NAME')}"
)

# Cria o engine — é ele que faz a conexão real com o MySQL
engine = create_engine(DATABASE_URL)

# Cria a sessão — é o que usamos para fazer queries no banco
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para todos os models herdarem
Base = declarative_base()


# Função que abre e fecha a sessão automaticamente em cada requisição
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
