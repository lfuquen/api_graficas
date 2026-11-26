#!/bin/bash
# Se ubica en la carpeta del script (api_graficas), sin importar desde donde se lance
cd "$(dirname "$0")"

source graficador_env/bin/activate

uvicorn app.main:app --reload
