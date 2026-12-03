# API de productos graficos de SOMO

API para la generación de los productos gráficos de SOMO según los estandares institucionales de DIMAR 

## Para correr la aplicacion

Ejecutar `despliegue.sh` para desplegar el contenedor `api_graficas`:

## Dependencias

`requirements.txt`: lo que la API necesita para funcionar

Para instalar las dependencias netas de la API
```bash
pip install -r requirements.txt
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


## Tener en cuenta cada vez

- Lanzar siempre desde `api_graficas` (el script lo hace solo): de ahi depende encontrar `app.main`.
- Por defecto la API queda en http://127.0.0.1:8000.
- Para detener el servidor: `Ctrl+C`.

## Opcional


