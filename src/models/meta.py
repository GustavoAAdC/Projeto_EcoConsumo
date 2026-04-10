# Representa cada meta de consumo definida pelo usuário.

from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from Projeto_EcoConsumo.src.database import Base
from datetime import datetime


class Meta(Base):
    __tablename__ = 'meta'

    id_meta      = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario   = Column(Integer, ForeignKey('usuario.id_usuario'), nullable=False)
    tipo_consumo = Column(String(20), nullable=False)    # 'energia', 'agua' ou 'material'
    valor_meta   = Column(Numeric(10, 2), nullable=False)
    periodo      = Column(String(20), nullable=False)    # 'mensal' ou 'semanal'
    data_criacao = Column(DateTime, default=datetime.utcnow)

    usuario = relationship('Usuario', back_populates='metas')
