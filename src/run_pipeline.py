# -----------------------------------------------------------------------------
# Orquestador Principal del Pipeline DFIR (Entregable 4 Híbrido)
# Este script:
# 1. Define un directorio de caso único.
# 2. Llama a Tarea 1 (run_acquisition.py) para adquirir artefactos.
# 3. Llama a Tarea 2 (analyze_metadata.py) para analizar los resultados.
# 4. Llama a Tarea 3a (summary.py) para construir el timeline técnico.
# 5. Llama a Tarea 3b (report_ai.py) para generar el informe ejecutivo con IA.
# -----------------------------------------------------------------------------

import subprocess
import argparse
import os
import sys
import logging
import json
from datetime import datetime, timezone
from pathlib import Path

# --- Configuración del Logger ---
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
        print(json.dumps(log_record, ensure_ascii=False))
        return
    
    log.handlers[0].stream.write(json.dumps(log_record, ensure_ascii=False) + '\n')

def run_task(command_list, task_name):
    """Ejecuta una tarea y registra el resultado."""
    log_event("info", f"Iniciando {task_name}...")
    try:
        cmd_str = " ".join(command_list)
        result = subprocess.run(command_list, capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            log_event("info", f"{task_name} completada.", {"stdout": result.stdout.strip()[:200]})
            return True
        else:
            log_event("error", f"{task_name} falló.", {"stderr": result.stderr.strip()})
            print(f"Error en {task_name}:\n{result.stderr}")
            return False
    except Exception as e:
        log_event("critical", f"Error crítico en {task_name}.", {"exception": str(e)})
        return False

def main():
    parser = argparse.ArgumentParser(description='Pipeline DFIR Completo (Entregable 4)')
    parser.add_argument('--source', required=True, help='Directorio fuente de datos simulados.')
    parser.add_argument('--case_dir', required=True, help='Directorio de salida del caso.')
    args = parser.parse_args()

    case_path = Path(args.case_dir).resolve()
    evidence_dir = case_path / "evidence"
    os.makedirs(evidence_dir, exist_ok=True)

    # Logger
    log_path = case_path / 'pipeline_log.jsonl'
    fh = logging.FileHandler(log_path, encoding='utf-8')
    log.addHandler(fh)

    src_dir = Path(__file__).resolve().parent
    python_exe = sys.executable

    try:
        log_event("info", "Iniciando Pipeline DFIR v1.0")

        # --- 1. ADQUISICIÓN ---
        script_acq = src_dir / "acquisition" / "run_acquisition.py"
        if not run_task([python_exe, str(script_acq), "--source", args.source, "--destination", str(evidence_dir)], "Tarea 1: Adquisición"):
            sys.exit(1)

        # --- 2. ANÁLISIS ---
        script_anl = src_dir / "analysis" / "analyze_metadata.py"
        if not run_task([python_exe, str(script_anl), "--case_dir", str(evidence_dir)], "Tarea 2: Análisis"):
            sys.exit(1)

        # --- 3. TIMELINE ---
        script_time = src_dir / "timeline" / "timeline.py"

        if script_time.exists():
            if not run_task([python_exe, str(script_time), "--case_dir", str(evidence_dir)], "Tarea 3a: Timeline"):
                sys.exit(1)
        else:
            log_event("warning", "Script de timeline no encontrado, saltando paso.")

        # --- 4. REPORTE IA ---
        script_rep = src_dir / "reporting" / "report_ai.py"
        if script_rep.exists():
            if not run_task([python_exe, str(script_rep), "--case_dir", str(evidence_dir)], "Tarea 3b: Reporte IA"):
                sys.exit(1)
        else:
            log_event("warning", "Script de reporte IA no encontrado, saltando paso.")

        log_event("info", "Pipeline finalizado exitosamente.")
        print(f"\nProceso completado. Revisa el reporte en: {evidence_dir / 'executive_summary.md'}")

    except Exception as e:
        log_event("critical", "Fallo general del pipeline.", {"exception": str(e)})
    finally:
        if log.handlers:
            log.handlers[0].close()

if __name__ == "__main__":
    main()