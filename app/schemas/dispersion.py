from typing import Optional
from pydantic import BaseModel, model_validator
from .comun import EsteticaSchema, Serie


class VariableScatter(BaseModel):
    nombre: str
    valores: Serie
    unidades: Optional[str] = None


class PeticionDispersion(BaseModel):
    variable_x: VariableScatter
    variable_y: VariableScatter
    estetica: EsteticaSchema

    @model_validator(mode="after")
    def validar_longitudes(self):
        nx, ny = len(self.variable_x.valores), len(self.variable_y.valores)
        if nx != ny:
            raise ValueError(
                f"'{self.variable_x.nombre}' tiene {nx} valores y '{self.variable_y.nombre}' tiene {ny}; deben coincidir"
            )
        return self
