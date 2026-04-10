from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from Projeto_EcoConsumo.src.database import get_db
from Projeto_EcoConsumo.src.models.usuario import Usuario
from Projeto_EcoConsumo.src.schemes.schemas import UsuarioCadastro, UsuarioLogin, UsuarioResposta, TokenResposta
from Projeto_EcoConsumo.src.config.auth import gerar_token, get_usuario_logado

router = APIRouter(prefix='/api/usuarios', tags=['Usuários'])


@router.post('/cadastro', response_model=UsuarioResposta, status_code=201,
             summary='Cadastrar novo usuário')
def cadastrar(dados: UsuarioCadastro, db: Session = Depends(get_db)):
    # Verifica se o email já está cadastrado
    if db.query(Usuario).filter(Usuario.email == dados.email).first():
        raise HTTPException(status_code=409, detail='Email já cadastrado.')

    # Cria o usuário e criptografa a senha com bcrypt
    novo = Usuario(nome=dados.nome, email=dados.email)
    novo.set_senha(dados.senha)
    db.add(novo)
    db.commit()
    db.refresh(novo)
    return novo


@router.post('/login', response_model=TokenResposta, summary='Fazer login')
def login(dados: UsuarioLogin, db: Session = Depends(get_db)):
    # Busca o usuário e valida a senha
    usuario = db.query(Usuario).filter(Usuario.email == dados.email).first()
    if not usuario or not usuario.verificar_senha(dados.senha):
        raise HTTPException(status_code=401, detail='Email ou senha incorretos.')

    # Gera e devolve o token JWT
    token = gerar_token(usuario.id_usuario)
    return {'token': token, 'usuario': usuario}


@router.get('/perfil', response_model=UsuarioResposta, summary='Ver perfil do usuário logado')
def perfil(id_usuario_logado: int = Depends(get_usuario_logado), db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.id_usuario == id_usuario_logado).first()
    if not usuario:
        raise HTTPException(status_code=404, detail='Usuário não encontrado.')
    return usuario


@router.delete('/conta', summary='Excluir conta do usuário logado')
def excluir_conta(id_usuario_logado: int = Depends(get_usuario_logado), db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.id_usuario == id_usuario_logado).first()
    if not usuario:
        raise HTTPException(status_code=404, detail='Usuário não encontrado.')
    db.delete(usuario)
    db.commit()
    return {'mensagem': 'Conta excluída com sucesso.'}
