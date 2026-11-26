from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field, model_validator
from .comun import EsteticaSchema, TipoMarcaAgua, MAX_CATEGORIAS, MAX_SERIES


class EsteticaBarrasSchema(EsteticaSchema):
    """
<<<<<<< HEAD
    Campos exclusivos de barras. Deben coincidir con EstiloBarras (utils/estilo/estilo_barras.py);
    lo verifica tests/test_contratos.py.
=======
    Campos exclusivos de barras. Deben coincidir con EstiloBarras (utils/estilo/estilo_barras.py):
    desde_estetica ignora en silencio los campos con nombre distinto.
>>>>>>> 0949993 (Base estable v1: robustez, operatividad y rampas por variable)
    """
    xlabel: Optional[str] = ""  # Heredado de EsteticaSchema; explicito por claridad del contrato
    tipo_marca_agua: Optional[TipoMarcaAgua] = Field(default="centro")  # Heredado; explicito por claridad del contrato
    ancho_barra: Optional[float] = Field(default=None, gt=0, le=1)
    color_borde: Optional[str] = None
    grosor_borde: Optional[float] = Field(default=None, ge=0)
    alpha: Optional[float] = Field(default=None, ge=0, le=1)
    mostrar_valores: Optional[bool] = None
    formato_valores: Optional[str] = None
    tamano_valores: Optional[int] = Field(default=None, gt=0)
    rotacion_etiquetas: Optional[int] = None
    rejilla_eje_valores: Optional[bool] = None


class PeticionBarras(BaseModel):
    categorias: List[str] = Field(max_length=MAX_CATEGORIAS)
    datos: Dict[str, List[float]] = Field(max_length=MAX_SERIES)   # longitud por serie = len(categorias)
    orientacion: Literal["vertical", "horizontal"] = "vertical"
    apiladas: bool = False
    estetica: EsteticaBarrasSchema

    @model_validator(mode="after")
    def validar_longitudes(self):
        if not self.datos:
            raise ValueError("'datos' debe contener al menos una serie")
        n = len(self.categorias)
        for nombre, valores in self.datos.items():
            if len(valores) != n:
                raise ValueError(
                    f"La serie '{nombre}' tiene {len(valores)} valores; se esperaban {n} (uno por categoria)"
                )
        return self
