# Plan de Implementación de Inteligencia Artificial

## 1. Propósito del uso de IA
La IA se utilizará en la **Tarea 3 (Reporte)** para consumir los datos técnicos (el `timeline.csv` y los `metadata_findings.json`) y generar un **resumen ejecutivo en lenguaje natural**. El objetivo es traducir la evidencia forense (listas de archivos, hashes y timestamps) en una narrativa coherente y fácil de entender para analistas o stakeholders no técnicos.

## 2. Punto del Flujo donde se Integrará
La IA se invocará **al final del pipeline**, después de que la Tarea 2 (Análisis) haya completado la extracción de metadatos y antes de finalizar el script `run_pipeline.py`.

El flujo será:
1.  **Tarea 1 (Adquisición)** -> `manifest.csv`
2.  **Tarea 2 (Análisis)** -> `metadata_findings.json`
3.  **Tarea 3 (Construcción de Timeline)** -> `timeline.csv`
4.  **Tarea 3 (Reporte IA)** -> Lee los hallazgos (JSON/CSV), los resume y llama a la API de IA.
5.  **Salida Final** -> `executive_summary.md`

## 3. Tipo de Modelo/API a Utilizar
Se utilizará un Modelo de Lenguaje Grande (LLM) a través de su API REST. Los candidatos son la **API de Google (Gemini)** o la **API de OpenAI (GPT)**, dependiendo de la facilidad de acceso y los créditos disponibles. La interacción se realizará mediante la librería `requests` de Python.

## 4. Ejemplo de Prompt Inicial
El prompt será estructurado para solicitar un formato específico (Markdown) y un tono analítico. Se enviará un resumen de los datos JSON/CSV al modelo.

**Archivo de plantilla:** [`/prompts/prompt_v1.json`](../prompts/prompt_v1.json)