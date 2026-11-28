"""Presentación local del proyecto EH2025 con demostraciones predefinidas."""

import json
import logging
import math
from pathlib import Path

import numpy as np
import pandas as pd
from flask import Flask, abort, jsonify, render_template, request

APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent
DATA_PATH = PROJECT_DIR / "datos_limpios.csv"
NOTEBOOK_PATH = PROJECT_DIR / "Grupo3 Proyecto Final EH2025.ipynb"

app = Flask(__name__)
app.logger.setLevel(logging.INFO)

# Se muestran secciones concretas del cuaderno, no se ejecuta texto del navegador.
FRAGMENTS = {
    "integracion": ("afc6a994", "# 3. Tabla consolidada cruda", 'print("Dimensión'),
    "muestreo": ("ff5c1e19", "def tamano_muestra_cochran", "N_hogares ="),
    "limpieza": ("113b5413", "    # 3. Indicadores booleanos", "    # 5. Variables derivadas"),
    "eda": ("59e9a52e", 'resumen_area =', 'print(resumen_area.to_string())'),
    "normalizacion": ("92adb970", "# 2. Transformacion logaritmica", "# Medicion de asimetria"),
    "calidad": ("f6ce1a92", "n_hogares = len(datos)", "archivo_registro ="),
}


def load_data(columns):
    if not DATA_PATH.is_file():
        raise FileNotFoundError(f"No se encontró {DATA_PATH.name} en {PROJECT_DIR}.")
    frame = pd.read_csv(DATA_PATH, usecols=columns)
    if frame.empty:
        raise ValueError(f"{DATA_PATH.name} no contiene hogares.")
    return frame


def notebook_fragment(name):
    cell_id, start, end = FRAGMENTS[name]
    with NOTEBOOK_PATH.open(encoding="utf-8") as file:
        notebook = json.load(file)
    for cell in notebook["cells"]:
        if cell.get("id") == cell_id:
            source = "".join(cell["source"])
            start_index = source.index(start)
            end_index = source.index(end, start_index)
            return source[start_index:end_index].strip()
    raise ValueError(f"No se encontró la celda {cell_id} en el cuaderno.")


def demo_muestreo():
    margins = {"5": 0.05, "3": 0.03, "2": 0.02}
    margin = request.args.get("margen", "5")
    if margin not in margins:
        abort(400, description="El margen permitido es 5, 3 o 2 por ciento.")
    data = load_data(["folio"])
    if data["folio"].isna().any() or not data["folio"].is_unique:
        raise ValueError("Cada hogar debe tener un folio único y no nulo para calcular la muestra.")
    n_hogares = len(data)
    e = margins[margin]
    n0 = 1.96**2 * 0.5 * 0.5 / e**2
    sample = math.ceil(n0 / (1 + (n0 - 1) / n_hogares))
    return {
        "title": "Cochran con corrección para población finita",
        "columns": ["Hogares de la base (N)", "Margen", "Tamaño calculado"],
        "rows": [[n_hogares, f"{margin} %", sample]],
        "note": "Ejercicio didáctico para la base disponible; no es el diseño oficial de la encuesta.",
    }


def demo_faltantes():
    labels = {
        "tiene_ylab_hogar": "Ingreso laboral del hogar",
        "tiene_ylab_jefe": "Ingreso laboral del jefe",
        "tiene_autoconsumo": "Autoconsumo alimentario",
        "tiene_compra_alim": "Compra alimentaria",
    }
    data = load_data(list(labels))
    rows = []
    for column, label in labels.items():
        if not data[column].isin([True, False]).all():
            raise ValueError(f"La columna {column} debe contener indicadores booleanos sin nulos.")
        missing = int((data[column] == False).sum())  # noqa: E712
        rows.append([label, missing, round(missing / len(data) * 100, 1)])
    return {
        "title": "Faltantes originales recuperados mediante banderas",
        "columns": ["Variable", "Hogares", "Porcentaje (%)"],
        "rows": rows,
        "note": "Las banderas conservan si el valor estaba presente antes de imputar; faltante no implica cero real.",
    }


def demo_ingresos():
    data = load_data(["nombre_area", "ylab_hogar", "gasto_total_monetario"])
    if data[["nombre_area", "ylab_hogar", "gasto_total_monetario"]].isna().any().any():
        raise ValueError("Las variables de área, ingreso y gasto no deben tener valores nulos.")
    result = data.groupby("nombre_area", observed=True).agg(
        hogares=("ylab_hogar", "size"),
        ingreso=("ylab_hogar", "median"),
        gasto=("gasto_total_monetario", "median"),
    )
    rows = [[str(area), int(row.hogares), round(float(row.ingreso), 2), round(float(row.gasto), 2)]
            for area, row in result.iterrows()]
    return {
        "title": "Medianas por área geográfica",
        "columns": ["Área", "Hogares", "Ingreso laboral (Bs/mes)", "Gasto monetario (Bs/mes)"],
        "rows": rows,
        "note": "Estadística descriptiva sin ponderar. Las medianas de ingreso y gasto se calculan por separado.",
    }


def demo_normalizacion():
    data = load_data(["gasto_total_monetario"])
    gasto = data["gasto_total_monetario"]
    if gasto.isna().any() or (gasto < 0).any():
        raise ValueError("El gasto monetario debe contener valores no negativos y sin nulos.")
    before = float(gasto.skew())
    after = float(np.log1p(gasto).skew())
    if not math.isfinite(before) or not math.isfinite(after):
        raise ValueError("No se pudo calcular la asimetría del gasto con estos datos.")
    return {
        "title": "Asimetría del gasto monetario antes y después",
        "columns": ["Transformación", "Asimetría"],
        "rows": [["Original", round(before, 2)], ["log1p", round(after, 2)]],
        "note": "Se calcula sobre todos los hogares de la tabla limpia, incluidos los valores cero.",
    }


DEMOS = {
    "muestreo": demo_muestreo,
    "faltantes": demo_faltantes,
    "ingresos": demo_ingresos,
    "normalizacion": demo_normalizacion,
}


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/fragmentos/<name>")
def fragment(name):
    if name not in FRAGMENTS:
        abort(404)
    try:
        return jsonify({"code": notebook_fragment(name)})
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        app.logger.error("No se pudo leer el fragmento %s: %s", name, error)
        return jsonify({"error": f"No se pudo leer el fragmento del cuaderno: {error}"}), 500


@app.get("/api/demostraciones/<name>")
def demo(name):
    if name not in DEMOS:
        abort(404)
    try:
        return jsonify(DEMOS[name]())
    except (OSError, ValueError, pd.errors.ParserError) as error:
        app.logger.error("No se pudo ejecutar la demostración %s: %s", name, error)
        return jsonify({"error": f"No se pudo ejecutar la demostración: {error}"}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
