import logging
from dataclasses import dataclass
from functools import lru_cache
from typing import Literal, Optional
import numpy as np
import shapefile
from shapely import STRtree
from shapely.geometry import box, shape
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.ticker import FuncFormatter, MaxNLocator
import cartopy
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from core.config import settings

# Shapefiles de Natural Earth incluidos en el proyecto: el servidor no depende de internet
cartopy.config["pre_existing_data_dir"] = str(settings.RUTA_CARTOPY)

CRS_DATOS = ccrs.PlateCarree()   # x, y de la peticion en grados: longitud [-180, 180], latitud

# Region cubierta por las capas de static/cartopy (debe coincidir con CAJA en recortar_shapefiles.py)
REGION_MAPA_BASE = (-86.0, -65.0, -5.0, 17.0)   # lon_min, lon_max, lat_min, lat_max

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class EstiloMapaColor:
    """
    Configuracion predeterminada institucional para mapas de color.
    Solo declara lo que difiere de la base de Matplotlib y de aplicar_estilo().
    """
    mapa_generico: str = "turbo"      # rampa de variable="generica" (fuera del catalogo RAMPAS_VARIABLE)
    niveles: int = 12                # niveles por defecto en modo contorno
    lineas_contorno: bool = False
    color_contorno: str = "k"
    grosor_contorno: float = 0.4
    alpha_contorno: float = 0.5

    # Mapa base
    escala_costa: str = "10m"         # Natural Earth: "10m" (detalle regional) o "50m"
    umbral_alta_resolucion: float = 5.0   # grados; si el lado mayor del mapa es menor, usa la costa DIMAR/CIOH
    color_tierra: str = "#d9d9d9"
    color_costa: str = "#4d4d4d"
    grosor_costa: float = 0.6
    color_rejilla: str = "#808080"
    grosor_rejilla: float = 0.4
    estilo_rejilla: str = "--"
    max_marcas: int = 6               # maximo de marcas de coordenadas por eje


@dataclass(frozen=True)
class RampaVariable:
    """
    Rampa de color institucional de una variable. La peticion no puede sobrescribirla.
    """
    mapa: str                                           # nombre en mpl.colormaps (incluye los "cmo.*" de cmocean)
    unidades: str                                       # etiqueta de la barra de color
    escala: Literal["lineal", "divergente"] = "lineal"
    invertida: bool = False
    centro: float = 0.0                                 # solo escala divergente: valor del color neutro


<<<<<<< HEAD
# Catalogo de variables. Al agregar una, agregarla tambien a VariableMapa (schemas/mapa_color.py);
# tests/test_contratos.py verifica que coincidan y que cada mapa exista en Matplotlib.
=======
# Catalogo de variables. Al agregar una, agregarla tambien a VariableMapa (schemas/mapa_color.py)
# con el mismo nombre; cada mapa debe existir en Matplotlib.
>>>>>>> 0949993 (Base estable v1: robustez, operatividad y rampas por variable)
RAMPAS_VARIABLE = {
    "viento":              RampaVariable("cmo.rain",    "m/s"),
    "precipitacion":       RampaVariable("cmo.rain",    "mm"),
    "temperatura_aire":    RampaVariable("cmo.thermal", "°C"),
    "presion_atmosferica": RampaVariable("cmo.balance", "hPa", escala="divergente", centro=1013),
    "oleaje":              RampaVariable("jet",         "m"),
    "swell":               RampaVariable("jet",         "m"),
    "densidad":            RampaVariable("cmo.thermal", "kg/m³", invertida=True),
    "corriente":           RampaVariable("cmo.speed",   "m/s"),
    "temperatura_mar":     RampaVariable("cmo.thermal", "°C"),
    "salinidad":           RampaVariable("cmo.haline",  "PSU", invertida=True),
    "nivel_mar":           RampaVariable("cmo.curl",    "m",   escala="divergente", centro=0),
}

VARIABLE_GENERICA = "generica"


def resolver_rampa(variable: str, unidades: Optional[str], estilo: EstiloMapaColor) -> RampaVariable:
    """
    Variables del catalogo: su rampa institucional.
    Variable generica (fuera del catalogo): rampa lineal predeterminada con las unidades de la peticion.
    """
    if variable != VARIABLE_GENERICA:
        return RAMPAS_VARIABLE[variable]
    # Registro para identificar variables que conviene agregar al catalogo
    logger.info("mapa_color con variable generica (unidades=%r)", unidades)
    return RampaVariable(estilo.mapa_generico, unidades or "")


def mapa_colores(rampa: RampaVariable):
    cmap = mpl.colormaps[rampa.mapa]
    return cmap.reversed() if rampa.invertida else cmap


def normalizacion(z: np.ma.MaskedArray, vmin, vmax, rampa: RampaVariable) -> Normalize:
    """
    Divergente: escala simetrica alrededor de rampa.centro para que el color neutro coincida con ese valor
    (p. ej. 1013 hPa en presion, 0 m en nivel del mar).
    Lineal: vmin/vmax de la peticion o, si faltan, los de los datos.
    """
    if rampa.escala == "divergente":
        c = rampa.centro
        distancias = [abs(v - c) for v in (vmin, vmax) if v is not None]
        limite = max(distancias) if distancias else float(np.abs(z - c).max())
        return Normalize(c - limite, c + limite)
    return Normalize(vmin, vmax)


def agregar_barra_color(ax: plt.Axes, mappable, etiqueta: str, fuente) -> None:
    barra = ax.figure.colorbar(mappable, ax=ax, pad=0.02)
    if etiqueta:
        barra.set_label(etiqueta, fontproperties=fuente)
    barra.outline.set_visible(False)


def _formato_lon(valor, _pos) -> str:
    if valor == 0 or abs(valor) == 180:
        return f"{abs(valor):g}°"
    return f"{abs(valor):g}°{'O' if valor < 0 else 'E'}"


def _formato_lat(valor, _pos) -> str:
    if valor == 0:
        return "0°"
    return f"{abs(valor):g}°{'S' if valor < 0 else 'N'}"


def _limites(valores: np.ndarray, media_celda: bool) -> tuple:
    """
    Limites de un eje (al menos 2 valores, lo garantiza el schema). Con media_celda (modo celdas)
    se amplian medio paso a cada lado, porque pcolormesh dibuja cada celda centrada en su coordenada.
    """
    v = np.sort(valores)
    if not media_celda:
        return v[0], v[-1]
    return v[0] - (v[1] - v[0]) / 2, v[-1] + (v[-1] - v[-2]) / 2


@lru_cache(maxsize=None)
def _capa_alta_resolucion(nombre: str) -> tuple:
    """
    Carga una sola vez (al iniciar, desde precargar_capas) las cuadriculas de la capa y su indice espacial.
    """
    lector = shapefile.Reader(str(settings.RUTA_COSTA_ALTA / nombre))
    geometrias = [shape(s.__geo_interface__) for s in lector.iterShapes()]
    return geometrias, STRtree(geometrias)


def precargar_capas() -> None:
    """
    Carga la costa de alta resolucion al iniciar cada worker, no con la primera peticion.
    """
    for nombre in ("tierra", "costa"):
        _capa_alta_resolucion(nombre)


def _geometrias_alta_resolucion(nombre: str, extension: list) -> list:
    """
    Solo las cuadriculas que tocan la extension del mapa.
    """
    geometrias, indice = _capa_alta_resolucion(nombre)
    lon0, lon1, lat0, lat1 = extension
    return [geometrias[i] for i in indice.query(box(lon0, lat0, lon1, lat1))]


def _capas_costa(extension: list, estilo: EstiloMapaColor) -> tuple:
    """
    Mapas pequenos (lado mayor < umbral): costa de alta resolucion DIMAR/CIOH.
    Regiones amplias: Natural Earth.
    """
    lado_mayor = max(extension[1] - extension[0], extension[3] - extension[2])
    if lado_mayor < estilo.umbral_alta_resolucion:
        return (cfeature.ShapelyFeature(_geometrias_alta_resolucion("tierra", extension), CRS_DATOS),
                cfeature.ShapelyFeature(_geometrias_alta_resolucion("costa", extension), CRS_DATOS))
    return (cfeature.LAND.with_scale(estilo.escala_costa),
            cfeature.COASTLINE.with_scale(estilo.escala_costa))


def configurar_mapa_base(ax: plt.Axes, x: np.ndarray, y: np.ndarray,
                         estilo: EstiloMapaColor, fuente, media_celda: bool) -> None:
    """
    Extension segun los datos, tierra y costa por encima de los datos (tapan celdas sobre tierra)
    y rejilla con coordenadas en español (O/E, N/S).
    """
    extension = [*_limites(x, media_celda), *_limites(y, media_celda)]
    ax.set_extent(extension, crs=CRS_DATOS)

    lon0, lon1, lat0, lat1 = REGION_MAPA_BASE
    if extension[0] < lon0 or extension[1] > lon1 or extension[2] < lat0 or extension[3] > lat1:
        logger.warning("Mapa %s fuera de la region del mapa base %s: esa parte se dibuja sin tierra ni costa",
                       [round(float(v), 2) for v in extension], REGION_MAPA_BASE)

    tierra, costa = _capas_costa(extension, estilo)
    # Borde del mismo color que el relleno: oculta las uniones entre cuadriculas de la costa de alta resolucion
    ax.add_feature(tierra, facecolor=estilo.color_tierra, edgecolor=estilo.color_tierra,
                   linewidth=0.5, zorder=2)
    ax.add_feature(costa, facecolor="none", edgecolor=estilo.color_costa,
                   linewidth=estilo.grosor_costa, zorder=3)

    rejilla = ax.gridlines(crs=CRS_DATOS, draw_labels=True, color=estilo.color_rejilla,
                           linewidth=estilo.grosor_rejilla, linestyle=estilo.estilo_rejilla, zorder=4)
    rejilla.top_labels = False
    rejilla.right_labels = False
    rejilla.xlocator = MaxNLocator(nbins=estilo.max_marcas, steps=[1, 2, 2.5, 5, 10])
    rejilla.ylocator = MaxNLocator(nbins=estilo.max_marcas, steps=[1, 2, 2.5, 5, 10])
    rejilla.xformatter = FuncFormatter(_formato_lon)
    rejilla.yformatter = FuncFormatter(_formato_lat)
    rejilla.xlabel_style = {"fontproperties": fuente}
    rejilla.ylabel_style = {"fontproperties": fuente}
