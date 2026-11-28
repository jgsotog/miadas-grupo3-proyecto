# Proyecto Integrador - Grupo 3

**Programa:** Maestría en Inteligencia Artificial y Data Science para la Transformación de Negocios (MIADAS)  
**Institución:** Universidad Mayor de San Andrés (UMSA), Postgrado en Informática  
**Módulo:** Módulo 2: Preparación, Recopilación y Análisis Exploratorio de Datos  
**Docente:** M.Sc. Marcelo Pinto Macedo  
**Equipo:** Grupo 3  
**Integrantes:** María Huampo, Limbert Nelson Escobar Mamani, Cristian Kelvin Espinoza Ortega, Jaime Gabriel Soto Gonzales  
**Caso de estudio:** Análisis de ingreso laboral y gastos de los hogares en Bolivia, Encuesta de Hogares EH2025 del INE

---

## 📌 Pregunta central de negocio

> **¿En qué medida la brecha de ingreso laboral entre el área urbana y rural condiciona la estructura del gasto en alimentos y no alimentos en los nueve departamentos de Bolivia, y cuáles departamentos registran mayor vulnerabilidad presupuestaria?**

---

## 🗂️ Datos utilizados

| Tabla | Nivel | Filas | Uso en el proyecto |
|---|---|---|---|
| `EH2025_Vivienda_1.csv` | Hogar | 12 726 | Departamento, área, tamaño del hogar y factor de expansión |
| `EH2025_Persona.csv` | Persona | 39 485 | Ingreso laboral, datos del jefe de hogar y fecha de nacimiento |
| `EH2025_Gastos_Alimentarios.csv` | Hogar × producto | 954 450 | Compra y autoconsumo de 75 productos |
| `EH2025_Gastos_No_Alimentarios.csv` | Hogar | 12 726 | 28 rubros de gasto mensual |

* **Fuente:** Instituto Nacional de Estadística de Bolivia, Encuesta de Hogares 2025, `BOL-INE-EH-2025`.
* **Forma de obtención:** descarga directa de los microdatos `.sav` desde el catálogo ANDA del INE: https://anda.ine.gob.bo/index.php/catalog/256
* **Conversión:** `convertir_sav.py` pasa cada `.sav` a `.csv` con `pyreadstat`.
* **Base analítica final:** 12 726 hogares, una fila por hogar, unidos por la clave `folio`.

---

## 🧭 Estructura del notebook

El notebook `Grupo3_Proyecto_Final_EH2025.ipynb` sigue la secuencia metodológica del módulo:

1. **Paso 0 · Carga y recopilación.** Fuente, forma de obtención y justificación de las cuatro tablas.
2. **S1 · Tipos de datos y escalas de medición.** Escalas de Stevens (1946), tipificación de variables y fechas en `datetime64`.
3. **S2 · Recopilación y diseño muestral.** Tamaño muestral con la fórmula de Cochran (1977), muestreo estratificado y factor de expansión.
4. **S3 · Fuentes, extracción e integración.** Agregación de persona y producto a hogar y unión relacional por `folio`.
5. **Limpieza documentada.** Las cinco etapas de la Sesión 7: perfilar, diagnosticar, corregir, validar y documentar.
6. **EDA.** Descriptiva, visualización por tipo de variable, correlación de Pearson y Spearman, y normalización.
7. **Calidad.** Cierre CRISP-DM y reporte ISO/IEC 25012.
8. **Conclusiones.** Respuesta a la pregunta de negocio, recomendaciones y limitaciones.

---

## 🧹 Limpieza de datos

| Problema | Casos | Decisión |
|---|---|---|
| Códigos nominales guardados como números | 12 726 | Convertir a `category` con las etiquetas del diccionario del INE |
| Fecha de nacimiento en tres columnas | 12 726 | Unir en una sola fecha y validar las 39 485 fechas |
| Ingreso laboral del jefe vacío | 2 309 | Bandera `tiene_ylab_jefe` e imputación de 0 Bs, porque son jefes que no trabajan |
| Hogares sin ningún perceptor de ingreso laboral | 1 200 | Bandera `tiene_ylab_hogar` e imputación de 0 Bs |
| Autoconsumo vacío | 9 093 | Bandera `tiene_autoconsumo` e imputación de 0 Bs |
| Compra de alimentos vacía | 102 | Bandera `tiene_compra_alim` e imputación de 0 Bs |
| Monto de alquiler vacío | 10 892 | Bandera `paga_alquiler`, se conserva el vacío porque son viviendas propias |
| Reglas de consistencia entre tablas | 8 | 11 de 12 reglas sin fallas. Se conservan y documentan 8 hogares con ingreso laboral mayor que `yhog` |
| Atípicos de ingreso con la regla de Tukey | 610 | Se conservan y se marcan con `es_atipico_ingreso` |
| Atípicos de gasto con la regla de Tukey | 613 | Se conservan y se marcan con `es_atipico_gasto` |

Toda la limpieza corre en una sola función `limpiar()` encadenada con `pipe`, validada con `assert` y registrada en `registro_decisiones.csv`.

---

## 📊 Principales hallazgos

* La mediana del ingreso laboral urbano es **Bs 4 325,77** y la rural **Bs 1 948,50**, es decir **2,2 veces** mayor.
* El hogar rural destina **63,25 %** de su gasto monetario a alimentos y el urbano **41,14 %**. Con autoconsumo el rural llega a **69,04 %**, como predice la Ley de Engel.
* La correlación de Spearman entre ingreso y proporción de gasto en alimentos es **−0,287**.
* **Potosí rural** es el grupo más vulnerable, con **51,6 %** de hogares en déficit laboral y un ratio de cobertura de **0,92**. Le siguen Cochabamba, Chuquisaca y Oruro rurales.
* El **64 %** de los hogares en déficit laboral cubre su gasto si se cuenta el ingreso total del hogar.

Las cifras describen la muestra y no están ponderadas con el factor de expansión.

---

## ✅ Reporte de calidad ISO/IEC 25012

| Característica | Valor | Valoración |
|---|---|---|
| Exactitud | 100 % | Alta |
| Completitud | 91,57 % en la tabla cruda, 100 % tras la limpieza | Media |
| Consistencia | 99,94 % | Alta |
| Credibilidad | 100 % | Alta |
| Actualidad | 12 meses de antigüedad | Alta |
| Trazabilidad | 100 % | Alta |
| Comprensibilidad | 100 % | Alta |
| Confidencialidad | 100 % | Alta |

El detalle de cada indicador está en el notebook y en `reporte_calidad_iso25012.csv`.

---

## 🐍 Requisitos de entorno

* **Python:** `3.13`, compatible con `Python >= 3.10`.
* **Librerías principales:**
  * `pandas` y `numpy` para manipular y transformar los microdatos.
  * `matplotlib` y `seaborn` para los gráficos.
  * `scikit-learn` para la normalización con `MinMaxScaler`, `StandardScaler` y `RobustScaler`.
  * `pyreadstat` para leer los archivos SPSS `.sav`.
  * `ipykernel` para ejecutar el notebook.
  * `openpyxl` para leer y escribir Excel.

---

## 🚀 Configuración del entorno virtual local

### 1. Abrir la carpeta del repositorio
Abre una terminal en la raíz del proyecto.

### 2. Crear el entorno virtual
```powershell
python -m venv .venv
```

### 3. Activar el entorno virtual
* **Windows PowerShell:**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
  Si PowerShell bloquea scripts, habilítalos con `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`.
* **Windows CMD:**
  ```cmd
  .\.venv\Scripts\activate.bat
  ```
* **macOS o Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 4. Instalar las dependencias
```powershell
pip install -r requirements.txt
```

---

## 💻 Uso desde Visual Studio Code

1. Abre la carpeta `miadas-grupo3-proyecto` en VS Code.
2. Presiona `Ctrl + Shift + P`, elige `Python: Select Interpreter` y selecciona el entorno `.venv`.
3. Copia los cuatro CSV de la EH2025 en la misma carpeta del notebook.
4. Abre `Grupo3_Proyecto_Final_EH2025.ipynb`, elige el kernel `.venv` en **Select Kernel** y presiona **Run All**.
5. Si solo tienes los `.sav` del INE, conviértelos antes con:
   ```powershell
   python convertir_sav.py
   ```

---

## ☁️ Cómo ejecutar en Google Colab

### Abrir el notebook
1. Entra a [Google Colab](https://colab.research.google.com/).
2. En la pestaña **GitHub** pega el enlace de este repositorio y elige `Grupo3_Proyecto_Final_EH2025.ipynb`. También puedes usar la pestaña **Upload** y subir el archivo.

### Cargar los datos
Los `.csv` y `.sav` no están en el repositorio por su tamaño, así que hay que subirlos a Colab.

#### Forma A · Subida directa a la sesión
1. En el panel izquierdo abre 📁 **Archivos**.
2. Sube los cuatro CSV:
   * `EH2025_Vivienda_1.csv`
   * `EH2025_Persona.csv`
   * `EH2025_Gastos_No_Alimentarios.csv`
   * `EH2025_Gastos_Alimentarios.csv`
3. Ejecuta el notebook. Los archivos se borran al cerrar la sesión.

#### Forma B · Google Drive, recomendada para archivos pesados
1. Sube los CSV a una carpeta de Drive, por ejemplo `MiDrive/Colab_Data/`.
2. Monta Drive en la primera celda:
   ```python
   from google.colab import drive
   drive.mount('/content/drive')
   ```
3. Cambia la ruta de lectura en la celda de carga:
   ```python
   DATA_PATH = '/content/drive/MyDrive/Colab_Data/'
   vivienda = pd.read_csv(DATA_PATH + 'EH2025_Vivienda_1.csv', low_memory=False)
   ```

En Colab `pandas`, `numpy`, `matplotlib`, `seaborn` y `scikit-learn` ya vienen instalados. Para convertir `.sav` instala `pyreadstat` con `!pip install pyreadstat`.

---

## 📁 Archivos del proyecto

### Incluidos en el repositorio
* `Grupo3_Proyecto_Final_EH2025.ipynb`: notebook final ejecutado con limpieza, EDA, calidad y conclusiones.
* `Grupo3 Informe Recoleccion Inicial.docx`: informe de recolección inicial de datos.
* `convertir_sav.py`: conversión de microdatos `.sav` a `.csv`.
* `requirements.txt`: dependencias del proyecto.
* `.gitignore`: reglas de exclusión de Git.
* `README.md`: este documento.

### Excluidos por `.gitignore`
* **Microdatos:** `*.sav` y `*.csv`, porque varios archivos superan el límite de tamaño de GitHub. Esto incluye los archivos que genera el notebook: `datos_limpios.csv`, `registro_decisiones.csv` y `reporte_calidad_iso25012.csv`.
* **Diccionario de datos:** `Diccionario_datos.pdf` y `Diccionario_datos.xml`, que se descargan del mismo catálogo del INE.
* **Entornos virtuales y caché:** `.venv/`, `__pycache__/` y `.ipynb_checkpoints/`.

---

## 🤖 Declaración de uso de IA generativa

El grupo usó **Claude**, un asistente de IA de Anthropic, para revisar el notebook contra la rúbrica, proponer la verificación de inconsistencias y los indicadores del reporte de calidad, redactar borradores de interpretaciones y conclusiones, y revisar las referencias en APA 7. El grupo ejecutó, revisó y validó todo el contenido antes de la entrega.

---

## 📚 Referencias principales

* Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS.
* Cochran, W. G. (1977). *Sampling techniques* (3.ª ed.). John Wiley & Sons.
* Instituto Nacional de Estadística. (2026). *Encuesta de Hogares 2025, EH 2025* [Conjunto de datos]. Archivo Nacional de Datos ANDA. https://anda.ine.gob.bo/index.php/catalog/256
* International Organization for Standardization. (2008). *ISO/IEC 25012:2008. Software engineering. Software product Quality Requirements and Evaluation (SQuaRE). Data quality model*. ISO.
* Stevens, S. S. (1946). On the theory of scales of measurement. *Science, 103*(2684), 677–680.
* Tukey, J. W. (1977). *Exploratory data analysis*. Addison-Wesley.
* Wickham, H. (2014). Tidy data. *Journal of Statistical Software, 59*(10), 1–23.

La lista completa está al final del notebook.
