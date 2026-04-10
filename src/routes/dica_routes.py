from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from Projeto_EcoConsumo.src.database import get_db
from Projeto_EcoConsumo.src.models.dica_sustentavel import DicaSustentavel
from Projeto_EcoConsumo.src.models.consumo import Consumo
from Projeto_EcoConsumo.src.schemes.schemas import DicaCriar, DicaResposta
from Projeto_EcoConsumo.src.config.auth import get_usuario_logado
from datetime import date
from typing import List

router = APIRouter(prefix='/api/dicas', tags=['Dicas Sustentáveis'])


@router.get('/', summary='Retorna dicas do tipo de consumo com maior impacto no mês')
def dicas_por_impacto(
    id_usuario_logado: int = Depends(get_usuario_logado),
    db: Session = Depends(get_db)
):
    hoje = date.today()
    inicio_mes = hoje.replace(day=1)

    # Soma o consumo por tipo no mês atual
    totais = db.query(
        Consumo.tipo_consumo,
        func.sum(Consumo.valor).label('total')
    ).filter(
        Consumo.id_usuario == id_usuario_logado,
        Consumo.data_registro >= inicio_mes,
        Consumo.data_registro <= hoje
    ).group_by(Consumo.tipo_consumo).all()

    if not totais:
        # Se não há consumo no mês, retorna dicas gerais
        dicas = db.query(DicaSustentavel).limit(3).all()
        return [{'id_dica': d.id_dica, 'tipo_consumo': d.tipo_consumo, 'descricao': d.descricao} for d in dicas]

    # Encontra o tipo com maior consumo
    tipo_maior = max(totais, key=lambda x: x.total).tipo_consumo
    dicas = db.query(DicaSustentavel).filter(DicaSustentavel.tipo_consumo == tipo_maior).all()

    return {
        'tipo_maior_impacto': tipo_maior,
        'dicas': [{'id_dica': d.id_dica, 'tipo_consumo': d.tipo_consumo, 'descricao': d.descricao} for d in dicas]
    }


@router.get('/{tipo}', response_model=List[DicaResposta],
            summary='Retorna dicas de um tipo específico de consumo')
def dicas_por_tipo(
    tipo: str,
    id_usuario_logado: int = Depends(get_usuario_logado),
    db: Session = Depends(get_db)
):
    tipos_validos = {'energia', 'agua', 'material'}
    if tipo not in tipos_validos:
        raise HTTPException(status_code=400, detail=f"Tipo inválido. Use: {', '.join(tipos_validos)}")

    return db.query(DicaSustentavel).filter(DicaSustentavel.tipo_consumo == tipo).all()


@router.post('/', response_model=DicaResposta, status_code=201,
             summary='Adicionar nova dica sustentável')
def adicionar_dica(dados: DicaCriar, db: Session = Depends(get_db)):
    nova = DicaSustentavel(tipo_consumo=dados.tipo_consumo, descricao=dados.descricao)
    db.add(nova)
    db.commit()
    db.refresh(nova)
    return nova
