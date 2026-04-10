# Representa cada registro de consumo feito por um usuário.

from sqlalchemy import Column, Integer, String, Numeric, Date, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from Projeto_EcoConsumo.src.database import Base


class Consumo(Base):
    __tablename__ = 'consumo'

    id_consumo     = Column(Integer, primary_key=True, autoincrement=True)
    id_usuario     = Column(Integer, ForeignKey('usuario.id_usuario'), nullable=False)
    tipo_consumo   = Column(String(20), nullable=False)   # 'energia', 'agua' ou 'material'
    valor          = Column(Numeric(10, 2), nullable=False)
    unidade_medida = Column(String(20), nullable=False)   # 'kWh', 'litros' ou 'kg'
    data_registro  = Column(Date, nullable=False)
    simulado       = Column(Boolean, default=False)       # RF04: registro simulado ou real

    usuario = relationship('Usuario', back_populates='consumos')
