# main.py — Arquivo principal da API EcoConsumo (FastAPI)
# Para rodar: uvicorn main:app --reload

from Projeto_EcoConsumo.src.routes import consumo_routes, dica_routes, meta_routes
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from Projeto_EcoConsumo.src.database import engine, Base
from Projeto_EcoConsumo.src.routes import usuario_routes

# Importa todos os models para que o Base os reconheça ao criar as tabelas
import Projeto_EcoConsumo.src.models.usuario
import Projeto_EcoConsumo.src.models.consumo
import Projeto_EcoConsumo.src.models.meta
import Projeto_EcoConsumo.src.models.dica_sustentavel

# Cria a aplicação FastAPI com título e descrição que aparecem na documentação
app = FastAPI(
    title='EcoConsumo API',
    description='API de monitoramento de consumo sustentável — energia, água e material.',
    version='1.0.0'
)

# Libera o acesso do app React Native à API
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['*'],
    allow_headers=['*']
)

# Cria as tabelas no banco automaticamente ao iniciar, se não existirem
Base.metadata.create_all(bind=engine)

# Registra todos os grupos de rotas
app.include_router(usuario_routes.router)
app.include_router(consumo_routes.router)
app.include_router(meta_routes.router)
app.include_router(dica_routes.router)


@app.get('/', tags=['Início'])
def raiz():
    return {
        'mensagem': 'API EcoConsumo funcionando!',
        'documentacao': 'Acesse /docs para ver todos os endpoints'
    }
