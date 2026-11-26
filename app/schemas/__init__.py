"""
Schemas de peticion: un archivo por grafica y comun.py para lo compartido.
Los graficadores y el router importan desde aqui: `from schemas import ...`
"""
from .comun import (
    MAX_SERIES,
    MAX_PUNTOS,
    MAX_CATEGORIAS,
    MAX_REGISTROS_VIENTO,
    MAX_CELDAS_MAPA,
    Serie,
    MarcaAguaLocalizada,
    TipoMarcaAgua,
    EsteticaSchema
)
from .serie_temporal import PeticionSerieTemporal
from .dispersion import VariableScatter, PeticionDispersion
from .barras import EsteticaBarrasSchema, PeticionBarras
from .rosa_vientos import PeticionRosaVientos
from .mapa_color import Longitud, Latitud, VariableMapa, PeticionMapaColor

__all__ = [
    # Comun
    "MAX_SERIES",
    "MAX_PUNTOS",
    "MAX_CATEGORIAS",
    "MAX_REGISTROS_VIENTO",
    "MAX_CELDAS_MAPA",
    "Serie",
    "MarcaAguaLocalizada",
    "TipoMarcaAgua",
    "EsteticaSchema",

    # Peticiones por grafica
    "PeticionSerieTemporal",
    "VariableScatter",
    "PeticionDispersion",
    "EsteticaBarrasSchema",
    "PeticionBarras",
    "PeticionRosaVientos",
    "Longitud",
    "Latitud",
    "VariableMapa",
    "PeticionMapaColor"
]
