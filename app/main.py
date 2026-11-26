import sys
from os import path
from contextlib import asynccontextmanager
import matplotlib
from fastapi import FastAPI

# Backend sin pantalla; debe fijarse antes de importar los graficadores (pyplot)
matplotlib.use("Agg")

sys.path.append(path.dirname(__file__))

from core.config import settings
from core.logs import configurar_logging

configurar_logging(settings.NIVEL_LOG)

from api.router import router as graficos_router
from utils.estilo.fuentes import registrar_fuentes
from utils.estilo.recursos import verificar_recursos
from utils.estilo.estilo_mapa_color import precargar_capas


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Al iniciar cada worker: falla si faltan recursos y deja cargado lo costoso
    verificar_recursos()
    registrar_fuentes()
    precargar_capas()
    yield


app = FastAPI(
    title=settings.NOMBRE,
    version=settings.VERSION,
    lifespan=lifespan
)


@app.get("/", tags=["Operación"])
def raiz():
    return {"servicio": settings.NOMBRE, "version": settings.VERSION, "documentacion": "/docs"}


@app.get("/health", tags=["Operación"])
def health():
    return {"estado": "ok", "version": settings.VERSION}


app.include_router(graficos_router)
