from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from Projeto_EcoConsumo.src.database import get_db
from Projeto_EcoConsumo.src.models.meta import Meta
from Projeto_EcoConsumo.src.schemes.schemas import MetaCriar, MetaAtualizar, MetaResposta
from Projeto_EcoConsumo.src.config.auth import get_usuario_logado
from typing import List

router = APIRouter(prefix='/api/metas', tags=['Metas'])

TIPOS_VALIDOS   = {'energia', 'agua', 'material'}
PERIODOS_VALIDOS = {'mensal', 'semanal'}


@router.post('/', response_model=MetaResposta, status_code=201, summary='Criar nova meta')
def criar_meta(
    dados: MetaCriar,
    id_usuario_logado: int = Depends(get_usuario_logado),
    db: Session = Depends(get_db)
):
    if dados.tipo_consumo not in TIPOS_VALIDOS:
        raise HTTPException(status_code=400, detail=f"Tipo inválido. Use: {', '.join(TIPOS_VALIDOS)}")
    if dados.periodo not in PERIODOS_VALIDOS:
        raise HTTPException(status_code=400, detail=f"Período inválido. Use: {', '.join(PERIODOS_VALIDOS)}")

    nova = Meta(
        id_usuario   = id_usuario_logado,
        tipo_consumo = dados.tipo_consumo,
        valor_meta   = dados.valor_meta,
        periodo      = dados.periodo
    )
    db.add(nova)
    db.commit()
    db.refresh(nova)
    return nova


@router.get('/', response_model=List[MetaResposta], summary='Listar todas as metas do usuário')
def listar_metas(
    id_usuario_logado: int = Depends(get_usuario_logado),
    db: Session = Depends(get_db)
):
    return db.query(Meta).filter(Meta.id_usuario == id_usuario_logado).all()


@router.put('/{id_meta}', response_model=MetaResposta, summary='Atualizar uma meta')
def atualizar_meta(
    id_meta: int,
    dados: MetaAtualizar,
    id_usuario_logado: int = Depends(get_usuario_logado),
    db: Session = Depends(get_db)
):
    meta = db.query(Meta).filter(
        Meta.id_meta == id_meta,
        Meta.id_usuario == id_usuario_logado
    ).first()

    if not meta:
        raise HTTPException(status_code=404, detail='Meta não encontrada.')

    if dados.valor_meta is not None:
        meta.valor_meta = dados.valor_meta
    if dados.periodo is not None:
        if dados.periodo not in PERIODOS_VALIDOS:
            raise HTTPException(status_code=400, detail=f"Período inválido. Use: {', '.join(PERIODOS_VALIDOS)}")
        meta.periodo = dados.periodo

    db.commit()
    db.refresh(meta)
    return meta


@router.delete('/{id_meta}', summary='Excluir uma meta')
def deletar_meta(
    id_meta: int,
    id_usuario_logado: int = Depends(get_usuario_logado),
    db: Session = Depends(get_db)
):
    meta = db.query(Meta).filter(
        Meta.id_meta == id_meta,
        Meta.id_usuario == id_usuario_logado
    ).first()

    if not meta:
        raise HTTPException(status_code=404, detail='Meta não encontrada.')

    db.delete(meta)
    db.commit()
    return {'mensagem': 'Meta excluída com sucesso.'}
