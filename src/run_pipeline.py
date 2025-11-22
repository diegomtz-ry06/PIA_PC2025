# -----------------------------------------------------------------------------
# Orquestador Principal del Pipeline DFIR (Entregable 3)
# Este script:
# 1. Define un directorio de caso único.
# 2. Llama a Tarea 1 (run_acquisition.py) para adquirir artefactos.
# 3. Llama a Tarea 2 (analyze_metadata.py) para analizar los resultados.
# 4. Demuestra el flujo técnico conectando las dos tareas.
# -----------------------------------------------------------------------------

import subprocess
import argparse
import os
import sys
import logging
import json
from datetime import datetime, timezone
from pathlib import Path

# --- Configuración del Logger JSONL (para el pipeline)
log = logging.getLogger('dfir_pipeline')
log.setLevel(logging.INFO)

def log_event(level, message, extra_data=None):
    log_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level.upper(),
        "module": "pipeline",
        "message": message,
    }
    if extra_data:
        log_record.update(extra_data)
    
    if not log.handlers:
        print(json.dumps(log_record, ensure_ascii=False)) # FIX: ensure_ascii
        return
    
    log.handlers[0].stream.write(json.dumps(log_record, ensure_ascii=False) + '\n')


def run_task(command_list, task_name):
    """Función genérica para ejecutar una tarea como subprocess."""
    log_event("info", f"Iniciando {task_name}...")
    try:
        result = subprocess.run(
            command_list,
            capture_output=True,
            text=True,
            encoding='utf-8',  # Intenta UTF-8 primero
            errors='replace'   # Reemplaza caracteres inválidos en lugar de fallar
        )
        
        if result.returncode == 0:
            log_event("info", f"{task_name} completada exitosamente.", {"stdout": result.stdout[:500]})
            return True
        else:
            stderr_safe = (result.stderr or "").replace('\ufffd', '?')
            log_event("error", f"Falló {task_name}.", {"stderr": stderr_safe, "returncode": result.returncode})
            return False
    except Exception as e:
        log_event("critical", f"Error ejecutando {task_name}.", {"exception": str(e)})
        return False


def main():
    parser = argparse.ArgumentParser(description='Pipeline Principal DFIR')
    parser.add_argument('--source', required=True, help='Directorio "fuente" simulado.')
    parser.add_argument('--case_dir', required=True, help='Directorio base para guardar todos los resultados del caso.')
    args = parser.parse_args()

    case_path = Path(args.case_dir).expanduser().resolve()
    
    # Directorio para la evidencia adquirida (subcarpeta de case_dir)
    evidence_dir = case_path / "evidence"
    
    # Crear el directorio del caso
    os.makedirs(evidence_dir, exist_ok=True)

    # Configurar el logger principal del pipeline
    log_path = case_path / 'pipeline_log.jsonl'
    fh = logging.FileHandler(log_path, encoding='utf-8')
    log.addHandler(fh)

    try:
        log_event("info", "Iniciando pipeline de DFIR.", {"source": args.source, "case": str(case_path)})

        # --- TAREA 1: ADQUISICIÓN
        script_acq = str(Path(__file__).parent / "acquisition" / "run_acquisition.py")
        cmd_acq = [
            sys.executable,
            script_acq,
            "--source", args.source,
            "--destination", str(evidence_dir)
        ]
        
        if not run_task(cmd_acq, "Tarea 1 (Adquisicion)"):
            log_event("critical", "La Tarea 1 fallo. Abortando pipeline.")
            sys.exit(1)

        # --- TAREA 2: ANÁLISIS
        script_anl = str(Path(__file__).parent / "analysis" / "analyze_metadata.py")
        cmd_anl = [
            sys.executable,
            script_anl,
            "--case_dir", str(evidence_dir)
        ]

        if not run_task(cmd_anl, "Tarea 2 (Análisis)"):
            log_event("critical", "La Tarea 2 fallo.")
            sys.exit(1)

        log_event("info", "Pipeline completado exitosamente.")
        print(f"Pipeline completado. Logs consolidados en: {case_path}")

        # -- TAREA 3: TIMELINE
        script_res = str(Path(__file__).parent / "summary" / "summary.py")
        cmd_res = [
            sys.executable,
            script_res,
            "--case_dir", str(evidence_dir)
        ]
        if not run_task(cmd_res, "Tarea 3 (TIMELINE)"):
            log_event("critical", "La Tarea 3 fallo.")
            sys.exit(1)

    except Exception as e:
        log_event("critical", "Error no manejado en el pipeline principal.", {"exception": str(e)})
    finally:
        if log.handlers:
            try:
                log.handlers[0].close()
                log.removeHandler(log.handlers[0])
            except Exception:
                pass

if __name__ == "__main__":
    main()