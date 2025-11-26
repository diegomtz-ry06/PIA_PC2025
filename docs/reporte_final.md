# Reporte Final - Cambios importantes en la planeación

> Este documento forma parte del entregable final del proyecto PIA. Su propósito es dejar constancia de los ajustes significativos realizados durante el desarrollo.

## Cambios en tareas técnicas
Originalmente se planeó una verificación de integridad estándar. Sin embargo, durante la implementación de la **Tarea 2**, detectamos una incompatibilidad crítica entre PowerShell y Python:
* **Problema:** PowerShell (`Get-FileHash`) genera hashes en mayúsculas, mientras que Python (`hashlib`) los genera en minúsculas. Esto causaba que la validación de integridad fallara falsamente.
* **Ajuste:** Se modificó el script de análisis para normalizar todos los hashes a minúsculas antes de la comparación, asegurando una verificación agnóstica al formato.

## Cambios en el uso de IA
Inicialmente, se consideró enviar los datos crudos a la IA.
* **Ajuste de Privacidad/Seguridad:** Se decidió implementar `python-dotenv` para gestionar la API Key mediante un archivo `.env` no versionado, en lugar de tener la clave en el código.
* **Optimización del Prompt:** Se refinó el prompt (`prompt_v1.json`) para que la IA actúe con un rol específico ("Analista Forense Senior") y genere el reporte directamente en formato Markdown con secciones predefinidas, mejorando la legibilidad del entregable final.

## Decisiones técnicas relevantes
1. **Manejo de CSV y Codificación:** Se detectó que los archivos CSV generados por PowerShell incluían un *Byte Order Mark* (BOM). Se cambió la lectura en Python a `utf-8-sig` para evitar errores de parsing en los encabezados.
2. **Logging Estructurado:** Se estandarizó el uso de logs en formato **JSONL** (`.jsonl`) en lugar de texto plano. Esto permite que cada módulo (adquisición, análisis, reporte) genere eventos que pueden ser fácilmente ingeridos por sistemas SIEM o analizados programáticamente.
3. **Orquestación Unificada:** Se implementó un script maestro (`run_pipeline.py`) que garantiza la ejecución secuencial y segura de las 4 etapas, deteniendo el proceso inmediatamente si una etapa crítica (como la adquisición) falla.

## Impacto en el entregable final
Estos cambios resultaron en un **Kit de Triaje Forense** mucho más robusto y profesional. El sistema ahora es resistente a errores de formato, protege las credenciales de la API y genera reportes ejecutivos que aportan valor real, en lugar de solo volcar datos técnicos. Se logró una automatización completa de extremo a extremo ("End-to-End").

## Confirmación de cierre
Confirmamos que la última actualización del repositorio fue realizada antes de la fecha límite establecida.
- **Estado:** Repositorio Completo y Funcional.