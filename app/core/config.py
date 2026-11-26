from pathlib import Path
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict

_BASE = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """
    Cada valor puede sobrescribirse con una variable de entorno con prefijo API_GRAFICAS_
    (p. ej. API_GRAFICAS_NIVEL_LOG=DEBUG).
    """
    model_config = SettingsConfigDict(env_prefix="API_GRAFICAS_")

    # - Identificacion y operacion
    NOMBRE: str = "API de Graficación SOMO"
    VERSION: str = "1.0.0"
    NIVEL_LOG: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    # - Rutas de recursos estaticos
    DIR_BASE: Path = _BASE
    RUTA_LOGOS: Path = _BASE / "static/logos"
    RUTA_FUENTES: Path = _BASE / "static/fonts"
    RUTA_CARTOPY: Path = _BASE / "static/cartopy"
    RUTA_COSTA_ALTA: Path = _BASE / "static/cartopy/costa_alta"


settings = Settings()
