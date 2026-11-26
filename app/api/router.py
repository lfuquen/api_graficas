import logging
from threading import Lock
from time import perf_counter
from fastapi import APIRouter, HTTPException, Response
from schemas import PeticionSerieTemporal, PeticionDispersion, PeticionBarras, PeticionRosaVientos, PeticionMapaColor
from graficadores.serie_temporal import SerieTemporalGrafico
from graficadores.dispersion import DispersionGrafico
from graficadores.barras import BarrasGrafico
from graficadores.rosa_vientos import RosaVientosGrafico
from graficadores.mapa_color import MapaColorGrafico

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/graficos", tags=["Graficadores Modulares"])

# pyplot y rcParams son globales: una grafica a la vez por proceso (aplicar_estilo corre en el constructor)
LOCK_GRAFICOS = Lock()
RESPUESTA_PNG = {200: {"content": {"image/png": {}}}}


def _responder_png(graficador: type, peticion, nombre: str) -> Response:
    """
    graficador: clase que hereda de BaseGrafico.
    """
    inicio = perf_counter()
    try:
        with LOCK_GRAFICOS:
            png = graficador.dibujar(peticion)
    except Exception:
        logger.exception("Fallo al generar %s", nombre)
        raise HTTPException(status_code=500, detail=f"No se pudo generar la grafica {nombre}")
    # Incluye la espera por el lock: refleja el tiempo que percibe el cliente
    logger.info("%s generada en %.2f s (%d KB)", nombre, perf_counter() - inicio, len(png) // 1024)
    return Response(
        content=png,
        media_type="image/png",
        headers={"Content-Disposition": f'inline; filename="{nombre}.png"'},
    )


@router.post("/serie_temporal", response_class=Response, responses=RESPUESTA_PNG)
def ep_serie_temporal(peticion: PeticionSerieTemporal):
    return _responder_png(SerieTemporalGrafico, peticion, "serie_temporal")

@router.post("/dispersion", response_class=Response, responses=RESPUESTA_PNG)
def ep_dispersion(peticion: PeticionDispersion):
    return _responder_png(DispersionGrafico, peticion, "dispersion")

@router.post("/barras", response_class=Response, responses=RESPUESTA_PNG)
def ep_barras(peticion: PeticionBarras):
    return _responder_png(BarrasGrafico, peticion, "barras")

@router.post("/rosa_vientos", response_class=Response, responses=RESPUESTA_PNG)
def ep_rosa_vientos(peticion: PeticionRosaVientos):
    return _responder_png(RosaVientosGrafico, peticion, "rosa_vientos")

@router.post("/mapa_color", response_class=Response, responses=RESPUESTA_PNG)
def ep_mapa_color(peticion: PeticionMapaColor):
    return _responder_png(MapaColorGrafico, peticion, "mapa_color")
