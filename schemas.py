from pydantic import BaseModel, EmailStr
from datetime import date, datetime
from typing import Optional


# Schemas de Usuário 

class UsuarioCadastro(BaseModel):
    # Dados necessários para criar uma conta
    nome:  str
    email: EmailStr   # valida automaticamente se é um email válido
    senha: str

class UsuarioLogin(BaseModel):
    # Dados necessários para fazer login
    email: EmailStr
    senha: str

class UsuarioResposta(BaseModel):
    # Formato dos dados do usuário que a API devolve (sem a senha)
    id_usuario:   int
    nome:         str
    email:        str
    data_criacao: Optional[datetime] = None

    class Config:
        from_attributes = True  # permite converter objeto SQLAlchemy para schema


# Schemas de Consumo 

class ConsumoCriar(BaseModel):
    # Dados necessários para registrar um consumo
    tipo_consumo:   str   # 'energia', 'agua' ou 'material'
    valor:          float
    unidade_medida: str   # 'kWh', 'litros' ou 'kg'
    data_registro:  date
    simulado:       Optional[bool] = False  # RF04: padrão é falso (registro real)

class ConsumoResposta(BaseModel):
    # Formato dos dados de consumo que a API devolve
    id_consumo:     int
    id_usuario:     int
    tipo_consumo:   str
    valor:          float
    unidade_medida: str
    data_registro:  date
    simulado:       bool

    class Config:
        from_attributes = True


# Schemas de Meta 

class MetaCriar(BaseModel):
    # Dados necessários para criar uma meta
    tipo_consumo: str    # 'energia', 'agua' ou 'material'
    valor_meta:   float
    periodo:      str    # 'mensal' ou 'semanal'

class MetaAtualizar(BaseModel):
    # Todos os campos são opcionais na atualização
    valor_meta: Optional[float] = None
    periodo:    Optional[str]   = None

class MetaResposta(BaseModel):
    # Formato dos dados de meta que a API devolve
    id_meta:      int
    id_usuario:   int
    tipo_consumo: str
    valor_meta:   float
    periodo:      str
    data_criacao: Optional[datetime] = None

    class Config:
        from_attributes = True


# Schemas de Dica 

class DicaCriar(BaseModel):
    tipo_consumo: str
    descricao:    str

class DicaResposta(BaseModel):
    id_dica:      int
    tipo_consumo: str
    descricao:    str

    class Config:
        from_attributes = True


# Schemas de Autenticação 

class TokenResposta(BaseModel):
    # Formato da resposta do login
    token:   str
    usuario: UsuarioResposta
