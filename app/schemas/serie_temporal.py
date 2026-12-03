from typing import Dict, List
import pandas as pd
from pydantic import BaseModel, Field, field_validator, model_validator
from .comun import EsteticaSchema, Serie, MAX_PUNTOS, MAX_SERIES


class PeticionSerieTemporal(BaseModel):
    fechas: List[str] = Field(max_length=MAX_PUNTOS)
    datos: Dict[str, Serie] = Field(max_length=MAX_SERIES)
    estetica: EsteticaSchema

    @field_validator("fechas")
    @classmethod
    def validar_fechas(cls, fechas):
        # Misma conversion que usa el graficador: una fecha invalida responde 422 y no 500
        try:
            pd.to_datetime(fechas)
        except (ValueError, TypeError) as error:
            raise ValueError(f"'fechas' contiene valores que no son fechas validas: {error}")
        return fechas

    @model_validator(mode="after")
    def validar_longitudes(self):
        if not self.datos:
            raise ValueError("'datos' debe contener al menos una serie")
        n = len(self.fechas)
        for nombre, valores in self.datos.items():
            if len(valores) != n:
                raise ValueError(
                    f"La serie '{nombre}' tiene {len(valores)} valores; se esperaban {n} (uno por fecha)"
                )
        return self
