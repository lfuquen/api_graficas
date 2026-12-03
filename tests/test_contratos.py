"""
Contratos entre dataclasses de estilo (utils/estilo) y schemas de peticion.
desde_estetica ignora en silencio los campos con nombre distinto: estas pruebas lo detectan.
"""
from dataclasses import fields
from typing import get_args
import matplotlib as mpl
from schemas import EsteticaSchema, EsteticaBarrasSchema, VariableMapa
from utils.estilo import EstiloBarras, EstiloMapaColor, RAMPAS_VARIABLE, VARIABLE_GENERICA


def test_contrato_estilo_barras():
    campos_estilo = {f.name for f in fields(EstiloBarras)}
    campos_schema = set(EsteticaBarrasSchema.model_fields) - set(EsteticaSchema.model_fields)
    assert campos_estilo == campos_schema


# --- Catalogo de rampas de mapa_color ---

def test_variables_mapa_coinciden_con_catalogo():
    assert set(get_args(VariableMapa)) == set(RAMPAS_VARIABLE) | {VARIABLE_GENERICA}


def test_rampas_existen_en_matplotlib():
    mapas = {nombre: rampa.mapa for nombre, rampa in RAMPAS_VARIABLE.items()}
    mapas[VARIABLE_GENERICA] = EstiloMapaColor().mapa_generico
    faltantes = {nombre: mapa for nombre, mapa in mapas.items() if mapa not in mpl.colormaps}
    assert not faltantes
