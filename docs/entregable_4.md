# Entregable 4 - Proyecto casi completo (90%)

> Este entregable forma parte del repositorio único del proyecto PIA. La propuesta técnica se encuentra en [ /proposals/propuesta.md](../proposals/propuesta.md).

## Flujo técnico consolidado
Se ha completado el flujo técnico de extremo a extremo, integrando las 4 fases del análisis forense digital:

1.  **Adquisición (Tarea 1):** El script `run_acquisition.py` orquesta a PowerShell para recolectar evidencia y generar un manifiesto de integridad (`manifest.csv`) con hashes SHA256.
2.  **Análisis (Tarea 2):** El script `analyze_metadata.py` verifica la integridad de la evidencia (detectando manipulaciones) y extrae metadatos técnicos (EXIF, autores, fechas) en `metadata_findings.json`.
3.  **Timeline (Tarea 3a):** El script `timeline.py` normaliza todos los timestamps a UTC y genera una línea de tiempo cronológica en `timeline.csv`.
4.  **Reporte con IA (Tarea 3b):** El script `report_ai.py` consume la línea de tiempo, carga un prompt dinámico desde JSON, consulta a la API de OpenAI y genera un resumen narrativo en `executive_summary.md`.

El orquestador principal (`run_pipeline.py`) ejecuta estas 4 etapas de forma secuencial y automatizada.

## IA integrada funcionalmente

* **Modelo/API utilizado:** OpenAI GPT-3.5-turbo (vía librería oficial `openai` y gestión de secretos con `python-dotenv`).
* **Punto de integración:** Módulo de Reporte (`src/reporting/report_ai.py`).
* **Mecanismo de Seguridad:** La API Key no se almacena en el código. Se carga dinámicamente desde un archivo `.env` local que está excluido del control de versiones (`.gitignore`).

**Ejemplo de entrada/salida:**
* **Entrada (Prompt dinámico):**
    > "Eres un analista forense... Analiza los siguientes datos: Se analizaron 15 eventos. Rango de fechas: 2025-10-01 a 2025-11-19..."
* **Salida (Markdown generado):**
    > "# Resumen Ejecutivo\n Durante el periodo analizado, se observó la creación de múltiples documentos PDF..."

## Evidencia reproducible

* **Archivos de salida:** Disponibles en `/examples/caso_004/evidence/` y `/examples/caso_005/evidence/`, siendo el caso 005 una salida más estructurada y pulida. Incluye el `executive_summary.md` final generado por la IA.
* **Logs estructurados:** Se generan logs JSONL detallados para cada etapa (`pipeline_log.jsonl`, `reporting_log.jsonl`, etc.) permitiendo una trazabilidad completa.
* **Script principal:** [ /src/run_pipeline.py](../src/run_pipeline.py)

## Documentación técnica

**Instalación de dependencias:**
```bash
pip install -r requirements.txt
# O manualmente:
pip install python-dotenv openai python-dateutil exifread PyPDF2 python-docx
```

## Ejecución
```bash
python src/run_pipeline.py --source "ruta/a/datos" --case_dir "examples/caso_00X"
```

## Colaboración
* **Diego Martínez:** Orquestación final y pruebas de integración del pipeline completo.
* **Daniel Diaz:** Desarrollo del módulo de Timeline y normalización de fechas.
* **Eduardo Tamez:** Implementación del módulo de IA, configuración de seguridad (.env) y ajustes finales de documentación.

## Observaciones
La integración T1 → T2 → T3 es ahora completamente funcional. El pipeline logra un flujo de datos reproducible desde la adquisición de evidencia, pasando por la verificación de integridad y extracción de metadatos, hasta la generación de un informe ejecutivo con IA.
