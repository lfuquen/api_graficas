import math
import logging
from typing import Annotated, List, Literal, Optional
from pydantic import BaseModel, Field, field_validator, model_validator
from .comun import EsteticaSchema, MAX_CELDAS_MAPA

logger = logging.getLogger(__name__)

# Grados decimales; inf/NaN no se aceptan como coordenada
Longitud = Annotated[float, Field(ge=-180, le=180, allow_inf_nan=False)]
Latitud = Annotated[float, Field(ge=-90, le=90, allow_inf_nan=False)]

# Variables con rampa institucional (RAMPAS_VARIABLE en utils/estilo/estilo_mapa_color.py).
<<<<<<< HEAD
# Al agregar una, agregarla en ambos lugares; tests/test_contratos.py verifica que coincidan.
=======
# Al agregar una, agregarla en ambos lugares con el mismo nombre.
>>>>>>> 0949993 (Base estable v1: robustez, operatividad y rampas por variable)
VariableMapa = Literal[
    "viento",
    "precipitacion",
    "temperatura_aire",
    "presion_atmosferica",
    "oleaje",
    "swell",
    "densidad",
    "corriente",
    "temperatura_mar",
    "salinidad",
    "nivel_mar",
    "generica",   # variable fuera del catalogo: rampa lineal predeterminada; admite 'unidades'
]


class PeticionMapaColor(BaseModel):
    variable: VariableMapa
    x: List[Longitud]
    y: List[Latitud]
    z: List[List[Optional[float]]]   # filas = len(y), columnas = len(x); None = sin dato
    tipo: Literal["celdas", "contorno"] = "celdas"
    vmin: Optional[float] = None     # rango de los datos; None = el de los datos
    vmax: Optional[float] = None
    niveles: Optional[int] = Field(default=None, ge=2)   # solo modo contorno; None = valor del estilo
    unidades: Optional[str] = None   # solo con variable="generica"; las demas las toman del catalogo
    estetica: EsteticaSchema

    @field_validator("z", mode="before")
    @classmethod
    def nan_como_sin_dato(cls, z):
        # NaN/inf (p. ej. json.dumps de numpy/pandas) equivalen a null: celda sin dato
        if not isinstance(z, list):
            return z
        return [
            [None if isinstance(v, float) and not math.isfinite(v) else v for v in fila]
            if isinstance(fila, list) else fila
            for fila in z
        ]

    @model_validator(mode="after")
    def validar_malla(self):
        if self.variable != "generica" and self.unidades is not None:
            # Prevalecen las unidades del catalogo; las de la peticion se descartan
            logger.warning(
                "mapa_color: unidades=%r ignoradas; '%s' usa las del catalogo",
                self.unidades, self.variable,
            )
            self.unidades = None
        if len(self.x) < 2 or len(self.y) < 2:
            raise ValueError("'x' e 'y' deben tener al menos 2 valores")
        n_celdas = len(self.x) * len(self.y)
        if n_celdas > MAX_CELDAS_MAPA:
            raise ValueError(f"La malla tiene {n_celdas} celdas; el maximo es {MAX_CELDAS_MAPA}")
        for nombre, valores in (("x", self.x), ("y", self.y)):
            pasos = [b - a for a, b in zip(valores, valores[1:])]
            if not (all(p > 0 for p in pasos) or all(p < 0 for p in pasos)):
                raise ValueError(f"'{nombre}' debe ser estrictamente creciente o decreciente, sin valores repetidos")
        if len(self.z) != len(self.y):
            raise ValueError(f"'z' tiene {len(self.z)} filas; se esperaban {len(self.y)} (una por valor de 'y')")
        for i, fila in enumerate(self.z):
            if len(fila) != len(self.x):
                raise ValueError(f"La fila {i} de 'z' tiene {len(fila)} valores; se esperaban {len(self.x)} (uno por valor de 'x')")
        if all(v is None for fila in self.z for v in fila):
            raise ValueError("'z' no contiene ningun valor valido")
        if self.vmin is not None and self.vmax is not None and self.vmin >= self.vmax:
            raise ValueError("'vmin' debe ser menor que 'vmax'")
        return self
