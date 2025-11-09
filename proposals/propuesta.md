# Propuesta técnica del proyecto PIA

## Título del proyecto
> DATASENTINEL

## Descripción general del proyecto
> Este proyecto consiste en el desarrollo de un kit de herramientas de software (usando Python y PowerShell) para automatizar las tareas iniciales de una investigación de Respuesta a Incidentes y Forense Digital (DFIR). El flujo de trabajo simulará la **adquisición** de artefactos digitales desde un entorno controlado, verificará su **integridad** mediante hashing, **analizará** los archivos para extraer metadatos (timestamps, autores, etc.), y **construirá** una línea de tiempo cronológica de los eventos. Finalmente, integrará una API de IA para generar un resumen ejecutivo de los hallazgos.

## Tareas propuestas

### Tarea 1
* **Título**: Adquisición Simulada de Artefactos y Creación de Manifiesto
* **Propósito**: Automatizar la copia segura de archivos de evidencia (logs, documentos, imágenes) desde un directorio *simulado* a una carpeta de caso. Calculará y registrará el hash SHA256 de cada archivo para asegurar la cadena de custodia y la integridad de la evidencia.
* **Rol o área relacionada**: DFIR (Adquisición / Preservación)
* **Entradas esperadas**:
    * Formato: Argumento de línea de comandos (ruta a la carpeta "fuente" simulada).
    * Ejemplo: `C:\Users\Test\Escritorio\SimulacionIncidente`
* **Salidas esperadas**:
    * Formato: Una carpeta de caso (`/examples/caso_001/`) que contiene los artefactos copiados y un archivo `manifest.csv`.
    * Ejemplo (`manifest.csv`):
        ```
        nombre_archivo,hash_sha256
        imagen_prueba.jpg,e3b0c442...
        documento_secreto.docx,a1b2c3d4...
        ```
* **Descripción del procedimiento**: Un script principal de Python (`argparse`) orquesta la tarea. Utiliza `subprocess` para invocar un script de PowerShell (`.ps1`), pasándole las rutas de origen y destino. El script de PowerShell usa `Copy-Item` para copiar los archivos y `Get-FileHash` para calcular los hashes, guardando los resultados en el `manifest.csv`.
* **Complejidad técnica**: Automatización (orquestación), Integración de dos lenguajes (Python + PowerShell), Parsing (generación de CSV).
* **Controles éticos**: Se usarán exclusivamente datos sintéticos (archivos de prueba creados por el equipo) en un entorno controlado (VM o directorio local). No se interactuará con sistemas reales.
* **Dependencias**: Python 3.x (`subprocess`, `argparse`), PowerShell 5+ (Cmdlets `Get-FileHash`, `Copy-Item`).

### Tarea 2
* **Título**: Verificación de Integridad y Extracción de Metadatos
* **Propósito**: Verificar que la evidencia adquirida no haya sido alterada comparando sus hashes actuales con los registrados en el manifiesto. Posteriormente, extraer metadatos relevantes (timestamps, autor, GPS, etc.) de los archivos verificados.
* **Rol o área relacionada**: DFIR (Análisis Forense)
* **Entradas esperadas**:
    * Formato: Carpeta de caso (`/examples/caso_001/`) que contiene artefactos y `manifest.csv`.
* **Salidas esperadas**:
    * Formato: Un archivo `metadata_findings.json` y logs (`.jsonl`)  que reporten el estado de verificación y los metadatos.
    * Ejemplo (JSON): `{"archivo": "imagen_prueba.jpg", "hash_verificado": true, "autor": "Nikon", "fecha_creacion": "2024-10-01..."}`
* **Descripción del procedimiento**: Un script de Python lee el `manifest.csv`. Para cada archivo, recalcula su hash SHA256 con `hashlib` y lo compara con el manifiesto. Luego, usa librerías específicas (`ExifRead`, `PyPDF2`, `python-docx`) para parsear los metadatos según la extensión del archivo.
* **Complejidad técnica**: Parsing de archivos binarios, Uso de librerías especializadas, Correlación (hash).
* **Controles éticos**: Se trabaja sobre copias de la evidencia. Cualquier discrepancia de hash será reportada claramente en los logs.
* **Dependencias**: Python 3.x, `hashlib`, `ExifRead` (o `Pillow`), `PyPDF2`, `python-docx`, `csv`, `json`.

### Tarea 3
* **Título**: Construcción de Timeline y Resumen Ejecutivo con IA
* **Propósito**: Consolidar todos los timestamps extraídos de los metadatos en una única línea de tiempo cronológica (normalizada a UTC) para facilitar la reconstrucción de eventos. Usar una API de IA  para generar un resumen narrativo de la actividad detectada.
* **Rol o área relacionada**: DFIR (Análisis / Reporte)
* **Entradas esperadas**:
    * Formato: Archivo `metadata_findings.json` generado por la Tarea 2.
* **Salidas esperadas**:
    * Formato: Un `timeline.csv` (ordenado por fecha/hora UTC) y un `executive_summary.md`  (con la narrativa generada por IA).
* **Descripción del procedimiento**: Un script de Python lee el JSON. Utiliza `datetime` y `python-dateutil` para parsear y normalizar todos los timestamps a UTC. Ordena los eventos cronológicamente y los guarda en `timeline.csv`. Prepara un resumen de los hallazgos (ej. "5 archivos creados, 2 modificados, 1 con GPS") y lo envía a una API de IA (ej. Gemini/OpenAI) pidiendo un "resumen ejecutivo en Markdown".
* **Complejidad técnica**: Correlación (temporal), Normalización de datos (timestamps UTC), Integración con API de IA, Automatización de reportes.
* **Controles éticos**: Se enviarán a la IA solo resúmenes estadísticos o metadatos no sensibles. Las claves API se gestionarán vía variables de entorno.
* **Dependencias**: Python 3.x, `python-dateutil`, `requests` (o librería de IA), `json`, `csv`.

## Estructura inicial del repositorio (ejemplo)
```plaintext
/
├── /docs/ # Documentación y entregables MD
├── /examples/ # Evidencia de ejecución, logs de salida
├── /proposals/ # Propuesta técnica
│ └── propuesta.md
├── /scripts/ # Scripts auxiliares (PowerShell, Bash)
├── /src/ # Código fuente Python
│ ├── /acquisition/ # Tarea 1
│ ├── /analysis/ # Tarea 2
│ └── /reporting/ # Tarea 3
├── .gitignore
└── README.md
```

## Asignación de roles del equipo 
| Integrante | Rol o responsabilidad |
| :--- | :--- |
| **Diego Martinez (@diegomtz-ry06)** | **Orquestador y Scripting PowerShell:** Tarea 1 (Python+PS), Estructura Repo, Git Master. |
| **Daniel Diaz (@DanDV-Hub)** | **Analista de Datos y Verificación:** Tarea 2 (Verificación hash, Extracción metadatos). |
| **Eduardo Tamez (@LaloT39)** | **Constructor de Timeline y Reportes (IA):** Tarea 3 (Timeline, Integración IA), Documentación. |
> Los roles están sujetos a cambios

## Declaración ética y legal
Este proyecto se desarrollará exclusivamente con datos sintéticos o simulados. No se utilizarán datos reales, credenciales privadas ni información sensible. Todos los experimentos se ejecutarán en entornos controlados. El equipo se compromete a documentar cualquier riesgo ético y aplicar medidas de mitigación adecuadas.

## Evidencia de colaboración inicial 
- [ ] Commits realizados por más de un integrante
- [ ] Actividad visible en GitHub desde el inicio del proyecto

## Ubicación de entregables posteriores
Todos los avances y entregables (entregable_2.md, entregable_3.md, etc.) estarán documentados en la carpeta `/docs` dentro de este mismo repositorio.

