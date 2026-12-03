import sys
import logging
from os import path
from contextlib import asynccontextmanager
import matplotlib
from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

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


logger = logging.getLogger(__name__)
MAX_ERRORES_LOG = 5   # errores detallados por peticion en el log; el resto solo se cuenta


@app.exception_handler(RequestValidationError)
async def manejar_422(request: Request, exc: RequestValidationError):
    """
    Omite 'input' del detalle: puede traer NaN (no serializable a JSON) o la peticion completa.
    Registra el motivo en el log para no depender del cuerpo de la respuesta.
    """
    errores = [{k: v for k, v in e.items() if k != "input"} for e in exc.errors()]
    resumen = "; ".join(
        f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in errores[:MAX_ERRORES_LOG]
    )
    if len(errores) > MAX_ERRORES_LOG:
        resumen += f" (+{len(errores) - MAX_ERRORES_LOG} errores mas)"
    logger.warning("422 en %s: %s", request.url.path, resumen)
    return JSONResponse(status_code=422, content={"detail": jsonable_encoder(errores)})


@app.get("/", tags=["Operación"])
def raiz():
    return {"servicio": settings.NOMBRE, "version": settings.VERSION, "documentacion": "/docs"}


@app.get("/health", tags=["Operación"])
def health():
    return {"estado": "ok", "version": settings.VERSION}


app.include_router(graficos_router)
