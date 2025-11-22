# Entregable 4 – Integración completa con Timeline y Reporte IA
> Este entregable forma parte del repositorio único del proyecto PIA. La propuesta técnica se encuentra en /proposals/propuesta.md.

## Tareas Integradas
Se ha logrado la integración funcional de las tres primeras tareas del pipeline de DFIR:
* **Tarea 1**: Adquisición Simulada de Artefactos (Implementada en Entregable 2)
* **Tarea 2**: Verificación de Integridad y Extracción de Metadatos (Implementada en Entregable 3)
* **Tarea 3**: Construcción de Timeline y Generación de Reporte Ejecutivo con IA (Implementada en este Entregable)

## Descripción de la Integración: El orquestador principal (/src/run_pipeline.py) ahora encadena las tres tareas.
* **La salida de la Tarea 1** (directorio de evidencia y manifest.csv) se utiliza como entrada para la Tarea 2 (/src/analysis/analyze_metadata.py).
* **La salida de la Tarea 2** (metadata_findings.json) y el timeline.csv se utilizan como entrada para la Tarea 3 (/src/reporting/report_ai.py).

El resultado final es un informe ejecutivo en Markdown (executive_summary.md), que traduce los hallazgos técnicos en un reporte claro y entendible para audiencias no técnicas.

### Uso de dos idiomas de programación
Este requisito se mantiene:
* **Python:** Orquestación del pipeline y análisis de metadatos.
* **PowerShell:** Adquisición simulada de artefactos y cálculo de hashes.

## Forma de integración: 
* El script run_pipeline.py (Python) invoca run_acquisition.py (Python), que a su vez ejecuta /scripts/acquire_artifacts.ps1 (PowerShell) mediante subprocess.run().
* Posteriormente, los resultados son procesados por analyze_metadata.py (Python) y finalmente por report_ai.py (Python), que conecta con la API de IA para generar el informe ejecutivo.

## Archivos relevantes:
* /scripts/acquire_artifacts.ps1
* /src/analysis/analyze_metadata.py
* /src/reporting/report_ai.py

## Implementación de la IA
La Tarea 3 se ha implementado con éxito:
* **Propósito:** Traducir hallazgos forenses técnicos (metadata_findings.json y timeline.csv) en un informe ejecutivo en lenguaje natural (executive_summary.md).
* **Modelo/API utilizado:** OpenAI GPT vía API REST.
* **Archivo del plan:** /docs/ai_plan.md
* **Prompt base:** /prompts/prompt_v1.json
* **Script principal:** /src/reporting/report_ai.py

## El script incluye:
* Lectura de evidencia (timeline.csv, metadata_findings.json).
* Construcción de un prompt en español con secciones definidas.
* Llamada a la API de IA para generar el informe.
* Manejo de logs estructurados en JSON para trazabilidad.
* Validación para evitar llamadas innecesarias si el informe ya existe.

## Evidencia reproducible
**Logs estructurados:** El pipeline genera logs JSONL limpios y correctos, verificando tanto escenarios de éxito como de error.
**Ejemplos de ejecución:**
* /examples/caso_002/ → Flujo exitoso con integridad verificada y reporte generado.
* /examples/caso_003/ → Flujo con falla de integridad, reflejada en el reporte ejecutivo.
**Salida final reproducible:**
* timeline.csv
* metadata_findings.json
* executive_summary.md

## Colaboración
* **Diego Martínez:** Implementación del orquestador (run_pipeline.py) y ajustes en analyze_metadata.py.
* **Daniel Diaz:** Desarrollo del script report_ai.py, integración de la API de IA y documentación del entregable.
* **Eduardo Tamez:** Organización de la estructura de scripts y validación de la salida reproducible del pipeline.

## Observaciones
La integración T1 → T2 → T3 es ahora completamente funcional. El pipeline logra un flujo de datos reproducible desde la adquisición de evidencia, pasando por la verificación de integridad y extracción de metadatos, hasta la generación de un informe ejecutivo con IA.
