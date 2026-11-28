# Presentación interactiva · Grupo 3

Presentación local de ocho diapositivas basada en `Presentacion_Grupo3_EH2025.md`, con fragmentos reales del cuaderno, notas para expositores y cuatro demostraciones ejecutadas por Python.

## Requisitos

- Python 3.10 o posterior.
- Los archivos `datos_limpios.csv` y `Grupo3 Proyecto Final EH2025.ipynb` en la carpeta **padre** de `presentación`, junto a este proyecto. No se modifican al usar la aplicación.
- Flask, pandas y NumPy, indicados en `requirements.txt`.

El CSV existente puede ser de una ejecución anterior. Antes de exponer, comprueben que corresponde a la última versión validada del cuaderno. Los resultados son descriptivos de la muestra sin ponderar. Las cifras explicativas incluidas en las diapositivas son fijas; las demostraciones se calculan cada vez con el CSV disponible y deben contrastarse si los datos cambian.

## Iniciar en Windows

Desde PowerShell, situado en la carpeta `Codigos`:

```powershell
.\.venv\Scripts\python.exe -m pip install -r ".\presentación\requirements.txt"
.\.venv\Scripts\python.exe ".\presentación\app.py"
```

Abrir **http://127.0.0.1:5000**. Para cerrar el servidor, pulsar `Ctrl+C` en la terminal que lo ejecuta.

Si no tienen el entorno `.venv`, crear uno en `Codigos` con `python -m venv .venv` y ejecutar los comandos anteriores. Para mover la presentación a otro equipo, copiar también los dos archivos indicados a la carpeta padre y crear el entorno allí.

## Durante la exposición

- Flechas izquierda/derecha del teclado o botones inferiores: cambiar de diapositiva.
- **Notas:** mostrar u ocultar el guion de la diapositiva activa.
- **Fragmento del cuaderno:** consultar el código real sin ejecutarlo.
- **Ejecutar Python:** ejecutar una demostración predefinida sobre el CSV local; no ejecuta texto escrito en el navegador. El botón de muestreo permite elegir el margen de error.
- **Pantalla completa:** activar o desactivar el modo presentación.
- **Imprimir / PDF:** abrir el diálogo del navegador; elegir orientación horizontal y «Guardar como PDF». Se imprimen las ocho diapositivas, no las notas ni controles interactivos.

La aplicación escucha solo en `127.0.0.1` y no está diseñada para publicarse en Internet. No requiere servicios externos para funcionar, salvo al abrir los enlaces de referencia.
