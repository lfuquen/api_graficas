"""
Peticion minima valida por endpoint de /api/v1/graficos.
Cada graficador nuevo debe agregar aqui la suya (lo exige test_todos_los_endpoints_tienen_payload).
"""
ESTETICA = {"titulo": "Prueba"}

PAYLOADS = {
    "serie_temporal": {
        "fechas": ["2026-01-01", "2026-01-02", "2026-01-03"],
        "datos": {"Temperatura": [25.1, 25.4, 25.0]},
        "estetica": ESTETICA,
    },
    "dispersion": {
        "variable_x": {"nombre": "x", "valores": [1, 2, 3]},
        "variable_y": {"nombre": "y", "valores": [3, 4, 5], "unidades": "m"},
        "estetica": ESTETICA,
    },
    "barras": {
        "categorias": ["A", "B"],
        "datos": {"serie": [1, 2]},
        "estetica": {**ESTETICA, "mostrar_valores": True},
    },
    "rosa_vientos": {
        "direcciones": [0, 90, 180, 270],
        "velocidades": [2, 5, 8, 0.2],
        "estetica": ESTETICA,
    },
    "mapa_color": {
        "variable": "temperatura_mar",
        "x": [-75.6, -75.5],
        "y": [10.3, 10.4],
        "z": [[1, 2], [3, None]],
        "estetica": ESTETICA,
    },
}
