from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from Projeto_EcoConsumo.src.database import get_db
from Projeto_EcoConsumo.src.models.consumo import Consumo
from Projeto_EcoConsumo.src.models.meta import Meta
from Projeto_EcoConsumo.src.schemes.schemas import ConsumoCriar, ConsumoResposta
from Projeto_EcoConsumo.src.config.auth import get_usuario_logado
from datetime import date, timedelta
from typing import Optional, List

router = APIRouter(prefix='/api/consumos', tags=['Consumos'])

TIPOS_VALIDOS = {'energia', 'agua', 'material'}


@router.post('/', response_model=ConsumoResposta, status_code=201,
             summary='Registrar novo consumo')
def registrar_consumo(
    dados: ConsumoCriar,
    id_usuario_logado: int = Depends(get_usuario_logado),
    db: Session = Depends(get_db)
):
    if dados.tipo_consumo not in TIPOS_VALIDOS:
        raise HTTPException(status_code=400, detail=f"Tipo inválido. Use: {', '.join(TIPOS_VALIDOS)}")

    novo = Consumo(
        id_usuario     = id_usuario_logado,
        tipo_consumo   = dados.tipo_consumo,
        valor          = dados.valor,
        unidade_medida = dados.unidade_medida,
        data_registro  = dados.data_registro,
        simulado       = dados.simulado
    )
    db.add(novo)
    db.commit()
    db.refresh(novo)
    return novo


@router.get('/', response_model=List[ConsumoResposta], summary='Listar histórico de consumos')
def listar_consumos(
    tipo_consumo: Optional[str] = Query(None, description="Filtrar por tipo: energia, agua ou material"),
    data_inicio:  Optional[date] = Query(None, description="Data inicial (YYYY-MM-DD)"),
    data_fim:     Optional[date] = Query(None, description="Data final (YYYY-MM-DD)"),
    id_usuario_logado: int = Depends(get_usuario_logado),
    db: Session = Depends(get_db)
):
    query = db.query(Consumo).filter(Consumo.id_usuario == id_usuario_logado)

    if tipo_consumo:
        query = query.filter(Consumo.tipo_consumo == tipo_consumo)
    if data_inicio:
        query = query.filter(Consumo.data_registro >= data_inicio)
    if data_fim:
        query = query.filter(Consumo.data_registro <= data_fim)

    return query.order_by(Consumo.data_registro.desc()).all()


@router.get('/progresso/{tipo}', summary='Calcular progresso da meta por tipo de consumo')
def progresso_meta(
    tipo: str,
    id_usuario_logado: int = Depends(get_usuario_logado),
    db: Session = Depends(get_db)
):
    if tipo not in TIPOS_VALIDOS:
        raise HTTPException(status_code=400, detail=f"Tipo inválido. Use: {', '.join(TIPOS_VALIDOS)}")

    meta = db.query(Meta).filter(
        Meta.id_usuario == id_usuario_logado,
        Meta.tipo_consumo == tipo
    ).first()

    if not meta:
        raise HTTPException(status_code=404, detail='Nenhuma meta encontrada para este tipo.')

    hoje = date.today()
    if meta.periodo == 'mensal':
        data_inicio = hoje.replace(day=1)
    else:
        data_inicio = hoje - timedelta(days=hoje.weekday())

    total = db.query(func.sum(Consumo.valor)).filter(
        Consumo.id_usuario   == id_usuario_logado,
        Consumo.tipo_consumo == tipo,
        Consumo.data_registro >= data_inicio,
        Consumo.data_registro <= hoje
    ).scalar() or 0

    valor_meta = float(meta.valor_meta)
    percentual = round((float(total) / valor_meta) * 100, 2) if valor_meta > 0 else 0
    diferenca  = round(float(total) - valor_meta, 2)

    return {
        'tipo_consumo':      tipo,
        'periodo':           meta.periodo,
        'consumo_acumulado': float(total),
        'valor_meta':        valor_meta,
        'percentual':        percentual,
        'diferenca':         diferenca,
        'dentro_da_meta':    diferenca <= 0
    }


@router.delete('/{id_consumo}', summary='Excluir um registro de consumo')
def deletar_consumo(
    id_consumo: int,
    id_usuario_logado: int = Depends(get_usuario_logado),
    db: Session = Depends(get_db)
):
    consumo = db.query(Consumo).filter(
        Consumo.id_consumo == id_consumo,
        Consumo.id_usuario == id_usuario_logado
    ).first()

    if not consumo:
        raise HTTPException(status_code=404, detail='Consumo não encontrado.')

    db.delete(consumo)
    db.commit()
    return {'mensagem': 'Consumo excluído com sucesso.'}
