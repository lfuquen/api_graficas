import os
import logging
from functools import lru_cache
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from core.config import settings

logger = logging.getLogger(__name__)

# Archivos de imagen corporativos
LOGO_PRINCIPAL = "escudo_dimar_ver.png"
LOGO_SEGUNDARIO = "escudo_dimar_hor.png"  # Opción alternativa


@lru_cache(maxsize=16)
def _logo_redimensionado(logo_filename: str, ancho_px: int):
    """
    Lee y redimensiona el logo una sola vez por (archivo, ancho).
    Retorna None si el archivo no existe.
    """
    ruta = os.path.join(settings.RUTA_LOGOS, logo_filename)
    if not os.path.exists(ruta):
        logger.warning("Logo no encontrado: %s", ruta)
        return None
    logo = Image.open(ruta).convert("RGBA")
    alto_px = int(ancho_px * logo.height / logo.width)
    return np.asarray(logo.resize((max(1, ancho_px), max(1, alto_px)), Image.LANCZOS))


def _tamano_px(fig: plt.Figure) -> tuple:
    """
    Tamano de la figura en pixeles; no requiere dibujarla.
    """
    ancho, alto = fig.get_size_inches() * fig.get_dpi()
    return int(round(ancho)), int(round(alto))


# Configuración de marca de agua localizada (predeterminada en el centro)
def marca_agua_localizada(
    fig: plt.Figure,
    logo_filename: str = LOGO_PRINCIPAL,
    alpha: float = 0.12,
    escala_relativa: float = 0.3,
    margen_px: int = 10,
    modo: str = "centro"  # Centro como ubicación predeterminada
) -> None:

    fig_w, fig_h = _tamano_px(fig)
    logo = _logo_redimensionado(logo_filename, int(fig_w * escala_relativa))
    if logo is None:
        return

    h, w = logo.shape[:2]
    posiciones = {
        "centro": ((fig_w - w) // 2, (fig_h - h) // 2),
        "inf_derecha": (fig_w - w - margen_px, margen_px),
        "inf_izquierda": (margen_px, margen_px),
        "sup_derecha": (fig_w - w - margen_px, fig_h - h - margen_px),
        "sup_izquierda": (margen_px, fig_h - h - margen_px),
    }
    xo, yo = posiciones[modo]
    fig.figimage(logo, xo=xo, yo=yo, alpha=alpha, zorder=10)


# Configuración de marca de agua en malla (opcional)
def marca_agua_malla(
    fig: plt.Figure,
    logo_filename: str = LOGO_PRINCIPAL,
    alpha: float = 0.12,
    escala_relativa: float = 0.1,
    spacing: int = 300
) -> None:

    fig_w, fig_h = _tamano_px(fig)
    logo = _logo_redimensionado(logo_filename, int(fig_w * escala_relativa))
    if logo is None:
        return

    for xo in range(0, fig_w, spacing):
        for yo in range(0, fig_h, spacing):
            fig.figimage(logo, xo=xo, yo=yo, alpha=alpha, zorder=10)


def aplicar_marca_agua(
    fig: plt.Figure,
    modo: str = "centro",
    logo_filename: str = LOGO_PRINCIPAL,
    **kwargs
) -> None:
    """
    Fachada del módulo de marcas de agua.
    Si no se pasan argumentos, aplica la marca centrada institucional por defecto.
    """
    if modo == "malla":
        marca_agua_malla(fig, logo_filename=logo_filename, **kwargs)
    else:
        marca_agua_localizada(fig, logo_filename=logo_filename, modo=modo, **kwargs)
