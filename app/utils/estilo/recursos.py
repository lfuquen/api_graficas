from pathlib import Path
from core.config import settings
from .fuentes import fuentes_disponibles, FUENTE_PREDETERMINADA
from .marca_agua import LOGO_PRINCIPAL


def verificar_recursos() -> None:
    """
    Verifica al iniciar que existan los recursos estaticos de la identidad institucional.
    Si falta alguno la API no arranca, en lugar de generar graficas incompletas sin aviso.
    """
    requeridos = [
        *(Path(ruta) for ruta in fuentes_disponibles[FUENTE_PREDETERMINADA].values()),
        settings.RUTA_LOGOS / LOGO_PRINCIPAL,
        settings.RUTA_COSTA_ALTA / "tierra.shp",
        settings.RUTA_COSTA_ALTA / "costa.shp",
    ]
    faltantes = [str(ruta) for ruta in requeridos if not ruta.exists()]
    if faltantes:
        raise RuntimeError(f"Recursos estaticos faltantes: {faltantes}")
