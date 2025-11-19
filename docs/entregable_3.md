# Entregable 3 - Integración parcial y plan de IA

> Este entregable forma parte del repositorio único del proyecto PIA. La propuesta técnica se encuentra en [`/proposals/propuesta.md`](../proposals/propuesta.md).

## Tareas Integradas
Se ha logrado la integración funcional de las primeras dos tareas del pipeline de DFIR:

* **Tarea 1**: Adquisición Simulada de Artefactos (Implementada en Entregable 2)
* **Tarea 2**: Verificación de Integridad y Extracción de Metadatos (Implementada en este Entregable)

**Descripción de la Integración:**
Se creó el orquestador principal (`/src/run_pipeline.py`) que encadena la Tarea 1 y la Tarea 2. La salida de la Tarea 1 (el directorio de evidencia y el `manifest.csv`) se utiliza como entrada directa para la Tarea 2 (`/src/analysis/analyze_metadata.py`), demostrando la conectividad del flujo de datos.


## Uso de Dos Lenguajes de Programación
Este requisito se cumple mediante la ejecución de la Tarea 1, la cual es orquestada por Python pero ejecuta un módulo funcional central en PowerShell.

* **Lenguajes utilizados**: Python + PowerShell
* **Forma de integración**: El script `run_pipeline.py` (Python) llama al script `run_acquisition.py` (Python), el cual a su vez invoca `/scripts/acquire_artifacts.ps1` (PowerShell) usando `subprocess.run()`. Este script de PowerShell realiza la recolección de archivos y el cálculo de hashes (`Get-FileHash`), demostrando la interoperabilidad.
* **Archivo relevante**: [`/scripts/acquire_artifacts.ps1`](../scripts/acquire_artifacts.ps1)

## Plan de Uso de IA
Se ha documentado el plan detallado para la implementación de la Tarea 3 (Reporte con IA).

* **Propósito del uso de IA**: Traducir los hallazgos forenses técnicos (JSON/CSV de metadatos y timestamps) en un resumen narrativo en lenguaje natural (Markdown).
* **Punto de integración en el flujo**: Al final del pipeline, después de que la Tarea 2 genere los `metadata_findings.json`.
* **Modelo/API previsto**: Google (Gemini) o OpenAI (GPT) vía API REST.
* **Archivo del plan**: [`/docs/ai_plan.md`](ai_plan.md)

## Prompt Inicial
Se ha creado una plantilla inicial para el prompt que se utilizará para consultar a la IA.

* **Archivo de plantilla**: [`/prompts/prompt_v1.json`](../prompts/prompt_v1.json)
* **Campos incluidos**: `version`, `tarea`, `template`, `instrucciones`.

## Evidencia Reproducible
* **Logs estructurados**: El pipeline ahora genera logs JSONL limpios y correctos, verificados en los casos 003 (falla de integridad) y 002 (éxito total).
* **Ejemplos de ejecución**: Las carpetas del caso (`/examples/caso_003/` y `/examples/caso_002/`) contienen salidas que demuestran tanto la ruta de éxito (hash_verified: true) como el escenario de falla (`hash_verified: false`), validando la lógica central del proyecto.


## Colaboración
* (Describir brevemente quién hizo qué para este entregable, similar al entregable 2).
- **Diego Martinez** se encargó de la implementación del script (`run_pipeline.py`), (`run_acquisition.py`), y la lógica de (`analyze_metadata.py`) en Python.
- **Daniel Diaz** colaboró en la elaboracion del plan de IA y el README del entregable 3.
- **Eduardo Tamez** ayudó a organizar la structura de los scripts y asegurandose de implementar correctamente el script (`analyze_metadata.py`).


## Observaciones
La integración T1 -> T2 es funcional. El siguiente paso (Entregable 4) será implementar la Tarea 3 (Construcción de Timeline y Reporte IA), completando así el flujo de datos desde la adquisición hasta el reporte final.