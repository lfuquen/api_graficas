import matplotlib.font_manager as fm
import pytest
from payloads import PAYLOADS
from utils.estilo import RAMPAS_VARIABLE, VARIABLE_GENERICA

PREFIJO = "/api/v1/graficos"


# --- Operacion ---

def test_health(cliente):
    r = cliente.get("/health")
    assert r.status_code == 200
    assert r.json()["estado"] == "ok"


# --- Graficadores ---

@pytest.mark.parametrize("nombre", PAYLOADS)
def test_genera_png(cliente, nombre):
    r = cliente.post(f"{PREFIJO}/{nombre}", json=PAYLOADS[nombre])
    assert r.status_code == 200, r.text
    assert r.headers["content-type"] == "image/png"
    assert r.content.startswith(b"\x89PNG")


@pytest.mark.parametrize("nombre", PAYLOADS)
def test_rechaza_peticion_vacia(cliente, nombre):
    assert cliente.post(f"{PREFIJO}/{nombre}", json={}).status_code == 422


@pytest.mark.parametrize("nombre", PAYLOADS)
@pytest.mark.parametrize("marca", ["centro", "malla", "sup_derecha", None])
def test_modos_marca_agua(cliente, nombre, marca):
    peticion = {**PAYLOADS[nombre], "estetica": {**PAYLOADS[nombre]["estetica"], "tipo_marca_agua": marca}}
    assert cliente.post(f"{PREFIJO}/{nombre}", json=peticion).status_code == 200


def test_todos_los_endpoints_tienen_payload(cliente):
    rutas = {r.path.rsplit("/", 1)[-1] for r in cliente.app.routes if r.path.startswith(f"{PREFIJO}/")}
    # Un graficador nuevo sin peticion de prueba en payloads.py hace fallar esta prueba
    assert rutas == set(PAYLOADS)


# --- Validaciones ---

def test_estetica_rechaza_campo_desconocido(cliente):
    peticion = {**PAYLOADS["dispersion"], "estetica": {"titlo": "mal escrito"}}
    assert cliente.post(f"{PREFIJO}/dispersion", json=peticion).status_code == 422


def test_campos_de_barras_solo_en_barras(cliente):
    peticion = {**PAYLOADS["dispersion"], "estetica": {"ancho_barra": 0.5}}
    assert cliente.post(f"{PREFIJO}/dispersion", json=peticion).status_code == 422


def test_fecha_invalida_responde_422(cliente):
    peticion = {**PAYLOADS["serie_temporal"], "fechas": ["2026-01-01", "no-es-fecha", "2026-01-03"]}
    assert cliente.post(f"{PREFIJO}/serie_temporal", json=peticion).status_code == 422


def test_limite_de_series(cliente):
    from schemas import MAX_SERIES
    datos = {f"s{i}": [1, 2] for i in range(MAX_SERIES + 1)}
    peticion = {**PAYLOADS["barras"], "datos": datos}
    assert cliente.post(f"{PREFIJO}/barras", json=peticion).status_code == 422


# --- Rampas por variable (mapa_color) ---

@pytest.mark.parametrize("variable", [*RAMPAS_VARIABLE, VARIABLE_GENERICA])
def test_mapa_color_por_variable(cliente, variable):
    peticion = {**PAYLOADS["mapa_color"], "variable": variable}
    assert cliente.post(f"{PREFIJO}/mapa_color", json=peticion).status_code == 200


def test_mapa_color_generica_con_unidades(cliente):
    peticion = {**PAYLOADS["mapa_color"], "variable": VARIABLE_GENERICA, "unidades": "mg/m³"}
    assert cliente.post(f"{PREFIJO}/mapa_color", json=peticion).status_code == 200


def test_mapa_color_catalogo_no_acepta_unidades(cliente):
    peticion = {**PAYLOADS["mapa_color"], "unidades": "K"}
    assert cliente.post(f"{PREFIJO}/mapa_color", json=peticion).status_code == 422


def test_mapa_color_variable_desconocida(cliente):
    peticion = {**PAYLOADS["mapa_color"], "variable": "clorofila"}
    assert cliente.post(f"{PREFIJO}/mapa_color", json=peticion).status_code == 422


def test_mapa_color_divergente_en_contorno(cliente):
    # Presion centrada en 1013 hPa con datos a ambos lados, en modo contorno
    peticion = {**PAYLOADS["mapa_color"], "variable": "presion_atmosferica", "tipo": "contorno",
                "z": [[1005, 1010], [1016, 1020]]}
    assert cliente.post(f"{PREFIJO}/mapa_color", json=peticion).status_code == 200


# --- Eficiencia ---

def test_fuentes_no_se_acumulan(cliente):
    cliente.post(f"{PREFIJO}/barras", json=PAYLOADS["barras"])
    n = len(fm.fontManager.ttflist)
    cliente.post(f"{PREFIJO}/barras", json=PAYLOADS["barras"])
    assert len(fm.fontManager.ttflist) == n
