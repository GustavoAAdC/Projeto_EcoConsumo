# Representa a tabela usuario do banco em forma de classe Python.

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from Projeto_EcoConsumo.src.database import Base
from datetime import datetime
import bcrypt


class Usuario(Base):
    __tablename__ = 'usuario'

    id_usuario   = Column(Integer, primary_key=True, autoincrement=True)
    nome         = Column(String(100), nullable=False)
    email        = Column(String(150), nullable=False, unique=True)
    senha        = Column(String(255), nullable=False)
    data_criacao = Column(DateTime, default=datetime.utcnow)

    # Relacionamentos com consumo e meta (cascade para deletar junto)
    consumos = relationship('Consumo', back_populates='usuario', cascade='all, delete-orphan')
    metas    = relationship('Meta',    back_populates='usuario', cascade='all, delete-orphan')

    def set_senha(self, senha_texto_puro: str):
        # Criptografa a senha com bcrypt antes de salvar no banco
        salt = bcrypt.gensalt()
        self.senha = bcrypt.hashpw(senha_texto_puro.encode('utf-8'), salt).decode('utf-8')

    def verificar_senha(self, senha_texto_puro: str) -> bool:
        # Compara a senha digitada com o hash armazenado no banco
        return bcrypt.checkpw(
            senha_texto_puro.encode('utf-8'),
            self.senha.encode('utf-8')
        )
