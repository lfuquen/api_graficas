# API de productos graficos de SOMO

API para la generación de los productos gráficos de SOMO según los estandares institucionales de DIMAR 

## Para correr la aplicacion

Ejecutar (activa el entorno `graficador_env` y lanza uvicorn desde `api_graficas`):

```bash
bash run_server-dev.sh
```

Alternativa manual, desde `api_graficas`:

```bash
source graficador_env/bin/activate
uvicorn app.main:app --reload
```

## Dependencias

<<<<<<< HEAD
- `requirements.txt`: lo que la API necesita para funcionar.
- `requirements-dev.txt`: lo anterior más las herramientas de desarrollo (notebooks).

Con el entorno activo:

```bash
pip install -r requirements-dev.txt
=======
`requirements.txt` contiene lo que la API necesita para funcionar. Con el entorno activo:

```bash
pip install -r requirements.txt
>>>>>>> 0949993 (Base estable v1: robustez, operatividad y rampas por variable)
```

## Endpoints de operación

| Ruta      | Uso |
|-----------|-----|
| `/`       | Nombre y versión del servicio |
| `/health` | Verificación de que la API está en línea |
| `/docs`   | Documentación interactiva |

Los graficadores están en `/api/v1/graficos/<grafica>` y responden directamente con la imagen PNG
(`Content-Type: image/png`); la API no guarda archivos en disco.

## Configuración

Los valores de `app/core/config.py` pueden sobrescribirse con variables de entorno con el prefijo
`API_GRAFICAS_`:

| Variable                  | Valor por defecto | Uso |
|---------------------------|-------------------|-----|
| `API_GRAFICAS_NIVEL_LOG`  | `INFO`            | `DEBUG`, `INFO`, `WARNING`, `ERROR` o `CRITICAL` |

Ejemplo: `API_GRAFICAS_NIVEL_LOG=DEBUG bash run_server-dev.sh`

## Comportamiento a tener en cuenta

- **Arranque:** la API verifica que existan las fuentes, el logo institucional y la costa de alta
  resolución en `app/static/`. Si falta alguno, no arranca y el log indica cuáles.
- **Logs:** cada gráfica generada registra su tiempo (incluida la espera en cola) y su tamaño.
- **Una gráfica a la vez por proceso:** Matplotlib usa configuración global, por eso las peticiones de
  un mismo proceso se atienden en orden.
- **Límites por petición:** definidos en `app/schemas/comun.py` (`MAX_SERIES`, `MAX_PUNTOS`,
  `MAX_CATEGORIAS`, `MAX_REGISTROS_VIENTO`, `MAX_CELDAS_MAPA`). Por encima de ellos la API responde 422.
  Son valores iniciales, a ajustar según el uso real de SOMO.
- **Estética:** los campos de `estetica` no reconocidos (p. ej. mal escritos) responden 422.

<<<<<<< HEAD
## Pruebas

<<<<<<< HEAD
Desde `api_graficas`, con el entorno activo y `requirements-dev.txt` instalado:

```bash
pytest
```

- `tests/test_endpoints.py`: cada graficador genera un PNG válido, rechaza peticiones inválidas y
  funciona con cada modo de marca de agua; además, validaciones y eficiencia (fuentes).
- `tests/test_contratos.py`: los campos de los dataclasses de estilo coinciden con sus schemas.
- `tests/payloads.py`: una petición mínima válida por graficador.

Ejecutar las pruebas antes de cada commit.
=======
Las pruebas automáticas se mantienen fuera del repositorio.
>>>>>>> 0949993 (Base estable v1: robustez, operatividad y rampas por variable)

=======
>>>>>>> d3c12e8 (Ajustes y creación de Dockerfile y .dockerignore)
## Agregar un graficador

1. **Schema:** crear `app/schemas/<grafica>.py` con `Peticion<Grafica>` (y su estética si la tiene)
   y exportarlo en `app/schemas/__init__.py`. Usar los límites `MAX_*` de `comun.py`.
2. **Estilo:** clasificarlo en uno de los tres niveles:
   - Global (`rcparams.py`, `fuentes.py`, `marca_agua.py`): se hereda sin hacer nada.
   - Ajustes sencillos: atributos de clase en el propio graficador (p. ej. `ALPHA`, `GROSOR_LINEA`).
   - Configuración compleja y exclusiva: `app/utils/estilo/estilo_<grafica>.py` con su dataclass,
     exportado en `app/utils/estilo/__init__.py`. No crear módulos de estilo comunes.
3. **Graficador:** crear `app/graficadores/<grafica>.py` con una clase que herede de `BaseGrafico` e
   implemente `plot(ax, peticion)`. Si aplica, sobrescribir `PROYECCION` y `KWARGS_LEYENDA`.
   `BaseGrafico.dibujar` ya se encarga de crear la figura, el título, la leyenda y la marca de agua.
4. **Endpoint:** en `app/api/router.py`, importar la clase y agregar:

   ```python
   @router.post("/<grafica>", response_class=Response, responses=RESPUESTA_PNG)
   def ep_<grafica>(peticion: Peticion<Grafica>):
       return _responder_png(<Grafica>Grafico, peticion, "<grafica>")
   ```

<<<<<<< HEAD
5. **Pruebas:** agregar su petición mínima en `tests/payloads.py` (si falta, `pytest` falla). Si la
   estética se sobrescribe con `desde_estetica`, agregar su prueba en `tests/test_contratos.py`.
6. Ejecutar `pytest`.
=======
5. Si la estética se sobrescribe con `desde_estetica`, los campos del dataclass de estilo deben llamarse
   igual que los del schema: los nombres distintos se ignoran en silencio.
>>>>>>> 0949993 (Base estable v1: robustez, operatividad y rampas por variable)

## Rampas de color por variable (mapa_color)

`mapa_color` exige `variable`. Cada variable del catálogo (`RAMPAS_VARIABLE` en
`app/utils/estilo/estilo_mapa_color.py`) define su rampa, unidades, escala (`lineal` o `divergente` con
su `centro`) y si la rampa va invertida; la petición no puede sobrescribirlos. `vmin`/`vmax` siguen
siendo de la petición, porque dependen de los datos.

Si la petición envía `unidades` con una variable del catálogo, no se rechaza: se ignoran, se usan las del
catálogo y queda un aviso en el log con las unidades descartadas.

Para una variable fuera del catálogo se usa `"variable": "generica"`: rampa lineal predeterminada
(`turbo`) y `unidades` opcionales. Cada uso queda en el log, para identificar variables que conviene
agregar al catálogo.

Para agregar una variable:

1. Agregarla a `RAMPAS_VARIABLE` (`app/utils/estilo/estilo_mapa_color.py`).
2. Agregar el mismo nombre a `VariableMapa` (`app/schemas/mapa_color.py`).
<<<<<<< HEAD
3. Ejecutar `pytest`: falla si los dos listados no coinciden o si la rampa no existe en Matplotlib.
=======
3. Verificar que la rampa exista en Matplotlib (`matplotlib.colormaps`).
>>>>>>> 0949993 (Base estable v1: robustez, operatividad y rampas por variable)

## Tener en cuenta cada vez

- Lanzar siempre desde `api_graficas` (el script lo hace solo): de ahi depende encontrar `app.main`.
- Por defecto la API queda en http://127.0.0.1:8000.
- Para detener el servidor: `Ctrl+C`.

## Opcional

Una sola vez, para poder lanzar el script con `./run_server-dev.sh`:

```bash
chmod +x run_server-dev.sh
```
