# Dicas globais de sustentabilidade separadas por tipo de consumo.

from sqlalchemy import Column, Integer, String, Text
from Projeto_EcoConsumo.src.database import Base


class DicaSustentavel(Base):
    __tablename__ = 'dica_sustentavel'

    id_dica      = Column(Integer, primary_key=True, autoincrement=True)
    tipo_consumo = Column(String(20), nullable=False)  # 'energia', 'agua' ou 'material'
    descricao    = Column(Text, nullable=False)
