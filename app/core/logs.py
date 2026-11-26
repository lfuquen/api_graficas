import logging


def configurar_logging(nivel: str) -> None:
    """
    Formato comun para los logs de la API (los de uvicorn conservan su propia configuracion).
    """
    logging.basicConfig(
        level=nivel,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
