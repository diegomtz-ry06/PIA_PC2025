# Entregable 2 - MVP funcional parcial

> Este entregable forma parte del repositorio único del proyecto PIA. La propuesta técnica se encuentra en [`/proposals/propuesta.md`](../proposals/propuesta.md).

## Tarea implementada
**Adquisición Simulada de Artefactos y Creación de Manifiesto**: [Tarea 1] Adquisición Simulada de Artefactos y Creación de Manifiesto

### Descripción funcional
Este MVP (Producto Mínimo Viable) implementa la Tarea 1 de nuestra propuesta de DFIR. Consiste en un orquestador de Python (`run_acquisition.py`) que llama a un script de PowerShell (`acquire_artifacts.ps1`) usando `subprocess`. El script de PowerShell simula la adquisición de artefactos (copiando archivos específicos como `.log`, `.jpg`, `.pdf`) de un directorio "fuente" a un directorio "destino". Durante este proceso, calcula el hash SHA256 de cada archivo copiado (usando `Get-FileHash`) y genera un `manifest.csv` que sirve como cadena de custodia inicial. El script de Python maneja la ejecución, captura los logs de PowerShell y genera su propio log de orquestación en formato `.jsonl`.

## Entradas utilizadas
- **Script de Python:** Argumentos de línea de comandos (`--source` y `--destination`).
- **Script de PowerShell:** Parámetros (`-SourcePath`, `-DestinationPath`, `-ManifestPath`) pasados por Python.
- **Datos:** Un directorio local con archivos sintéticos (ej. `/examples/datos_simulados/`) que contienen archivos `.jpg`, `.pdf`, `.docx` y `.log`.

## Salidas generadas
- **Artefactos Copiados:** Una copia de los archivos de origen en el directorio destino (ej. `/examples/caso_001/`).
- **Manifiesto de Hashes:** Un archivo `/examples/caso_001/manifest.csv` con el nombre y hash de los archivos.
- ¿**Logs Estructurados:** Un archivo `/examples/caso_001/acquisition_log.jsonl` con el registro de la ejecución.

## Evidencia reproducible
- **Ruta a ejemplos de ejecución**: [`/examples/caso_001/`](../examples/caso_001/) (Contiene las salidas generadas: `manifest.csv`, `acquisition_log.jsonl`, y los artefactos copiados).
- **Ruta a logs estructurados**: [`/examples/caso_001/acquisition_log.jsonl`](../examples/caso_001/acquisition_log.jsonl)
- **Script de ejecución**: [`/src/acquisition/run_acquisition.py`](../src/acquisition/run_acquisition.py) (Script orquestador) y [`/scripts/acquire_artifacts.ps1`](../scripts/acquire_artifacts.ps1) (Script ejecutor).

## Documentación técnica
- El script de Python utiliza `argparse` para la entrada de CLI y `logging` para la salida de logs JSONL.
- La comunicación entre Python y PowerShell se realiza mediante `subprocess.run()`, capturando `stdout` y `stderr`.
- El script de PowerShell utiliza `Get-FileHash` y `Export-Csv` para generar el manifiesto de forma nativa.

## Colaboración
- **Diego Martinez** se encargó de la implementación del script de PowerShell (`acquire_artifacts.ps1`) y la lógica de `subprocess` en Python.
- **Daniel Diaz** colaboró en la definición de la estructura del manifiesto y la configuración del entorno de prueba.
- **Eduardo Tamez** implementó el sistema de `logging` en formato `.jsonl` y redactó la documentación de este entregable.
- (Evidencia de commits, issues y PRs correspondientes en GitHub).

## Observaciones
- La Tarea 1 está funcional. El siguiente paso (Tarea 2) será leer este `manifest.csv` y los artefactos para verificarlos con `hashlib` y extraer sus metadatos.