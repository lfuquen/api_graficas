from typing import Annotated, List, Optional, Literal, Union
from pydantic import BaseModel, ConfigDict, Field

"""
Limites de tamano por peticion (primera version; ajustar segun el uso real de SOMO).
Una peticion por encima de estos valores responde 422 en lugar de bloquear el proceso.
"""
MAX_SERIES = 20               # la paleta extendida tiene 32 colores
MAX_PUNTOS = 100_000          # por serie / variable
MAX_CATEGORIAS = 200
MAX_REGISTROS_VIENTO = 1_000_000
MAX_CELDAS_MAPA = 1_000_000   # p. ej. 1000 x 1000

Serie = Annotated[List[float], Field(max_length=MAX_PUNTOS)]

"""
Opciones de marca de agua localizada
"""
MarcaAguaLocalizada = Literal[
    "centro",
    "inf_derecha",
    "inf_izquierda",
    "sup_derecha",
    "sup_izquierda"]

"""
Tipos de marca de agua disponibles
"""
TipoMarcaAgua = Union[
    Literal["malla"],
    MarcaAguaLocalizada
]

"""
Definiciones esteticas comunes a todos los graficadores
"""
class EsteticaSchema(BaseModel):
    titulo: Optional[str] = ""
    xlabel: Optional[str] = ""
    ylabel: Optional[str] = ""
    leyenda: bool = True
    tipo_marca_agua: Optional[TipoMarcaAgua] = Field(default="centro")
    # Campos desconocidos (p. ej. mal escritos) responden 422 en lugar de ignorarse en silencio
    model_config = ConfigDict(extra="forbid")
