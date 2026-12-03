from typing import Annotated, List, Literal, Optional
from pydantic import BaseModel, Field, model_validator
from .comun import EsteticaSchema, MAX_REGISTROS_VIENTO


class PeticionRosaVientos(BaseModel):
    direcciones: List[Annotated[float, Field(ge=0, le=360)]] = Field(max_length=MAX_REGISTROS_VIENTO)
    velocidades: List[Annotated[float, Field(ge=0)]] = Field(max_length=MAX_REGISTROS_VIENTO)
    unidades: str = "m/s"
    n_sectores: Literal[8, 16, 32] = 16
    intervalos_velocidad: Optional[List[Annotated[float, Field(ge=0)]]] = None   # None = calculo segun los datos
    umbral_calma: float = Field(default=0.5, ge=0)
    estetica: EsteticaSchema

    @model_validator(mode="after")
    def validar_datos(self):
        if not self.direcciones:
            raise ValueError("'direcciones' debe contener al menos un valor")
        if len(self.direcciones) != len(self.velocidades):
            raise ValueError(
                f"'direcciones' tiene {len(self.direcciones)} valores y 'velocidades' tiene {len(self.velocidades)}; deben coincidir"
            )
        if self.intervalos_velocidad is not None:
            if not self.intervalos_velocidad:
                raise ValueError("'intervalos_velocidad' no puede ser una lista vacia")
            if any(b <= a for a, b in zip(self.intervalos_velocidad, self.intervalos_velocidad[1:])):
                raise ValueError("'intervalos_velocidad' debe ser estrictamente creciente")
        return self
