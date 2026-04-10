from jose import JWTError, jwt
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os

# Esquema de segurança Bearer Token — aparece como cadeado na documentação
bearer_scheme = HTTPBearer()


def gerar_token(id_usuario: int) -> str:
    # Cria o token JWT com o ID do usuário e a data de expiração
    payload = {
        'id_usuario': id_usuario,
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, os.getenv('SECRET_KEY', 'chave-padrao'), algorithm='HS256')


def get_usuario_logado(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> int:
    # Valida o token e retorna o ID do usuário logado
    # Essa função é usada como dependência nas rotas protegidas
    erro_credencial = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Token inválido ou expirado. Faça login novamente.',
        headers={'WWW-Authenticate': 'Bearer'}
    )
    try:
        token = credentials.credentials
        dados = jwt.decode(token, os.getenv('SECRET_KEY', 'chave-padrao'), algorithms=['HS256'])
        id_usuario = dados.get('id_usuario')
        if id_usuario is None:
            raise erro_credencial
        return id_usuario
    except JWTError:
        raise erro_credencial
