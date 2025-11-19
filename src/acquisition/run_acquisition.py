# -----------------------------------------------------------------------------
# Tarea 1: Orquestador de Adquisición
# Este script de Python:
# 1. Usa argparse para recibir la ruta fuente y destino.
# 2. Configura un logger para escribir en formato JSON Lines (.jsonl).
# 3. Llama al script 'acquire_artifacts.ps1' usando subprocess.
# 4. Registra la salida (stdout/stderr) de PowerShell en el log.
# -----------------------------------------------------------------------------

import subprocess
import argparse
import logging
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# --- Configuración del Logger JSONL

# logger global
log = logging.getLogger('dfir_acquisition')
log.setLevel(logging.INFO)

# Formatear y registrar en JSON
def log_event(level, message, extra_data=None):
    """Registra un evento en formato JSONL."""
    log_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level.upper(),
        "module": "acquisition",
        "message": message,
    }
    if extra_data:
        log_record.update(extra_data)

    # Asegurar que al menos un handler exista
    if not log.handlers:
        # escribir por defecto a stdout si no hay handler configurado
        print(json.dumps(log_record, ensure_ascii=False)) # FIX: ensure_ascii
        return
    
    # Escribe el registro JSON en una línea
    log.handlers[0].stream.write(json.dumps(log_record, ensure_ascii=False) + '\n')

# -----------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='Orquestador de Adquisición DFIR')
    parser.add_argument('--source', required=True, help='Directorio "fuente" simulado para adquirir artefactos.')
    parser.add_argument('--destination', required=True, help='Directorio "destino" para guardar la evidencia.')
    args = parser.parse_args()

    src_path = str(Path(args.source).expanduser().resolve())
    dst_path = str(Path(args.destination).expanduser().resolve())

    os.makedirs(args.destination, exist_ok=True)
    
    log_path = os.path.join(args.destination, 'acquisition_log.jsonl')
    fh = logging.FileHandler(log_path, encoding='utf-8')
    log.addHandler(fh)

    try:
        log_event("info", "Iniciando proceso de adquisicion.")
        # Construir la ruta al script de PowerShell buscando la carpeta DATASENTINEL
        file_path = Path(__file__).resolve()
        repo_dir = None
        for p in file_path.parents:
            if p.name.lower() == "datasentinel":
                repo_dir = p
                break
        # fallback: dos niveles arriba desde src si no se encuentra
        if repo_dir is None:
            repo_dir = file_path.parents[2] if len(file_path.parents) > 2 else file_path.parent

        script_path = str(repo_dir.joinpath("scripts", "acquire_artifacts.ps1"))

        if not os.path.exists(script_path):
            log_event("error", "Script de PowerShell no encontrado.", {"path": script_path})
            sys.exit(1)

        manifest_path = os.path.join(dst_path, 'manifest.csv')

        # Comando para ejecutar PowerShell
        command = [
            'powershell.exe',
            '-ExecutionPolicy', 'Bypass',
            '-File', script_path,
            '-SourcePath', src_path,
            '-DestinationPath', dst_path,
            '-ManifestPath', manifest_path
        ]

        log_event("info", "Ejecutando script PowerShell...", {"command": " ".join(command)})

        # --- Ejecutar el script
        result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', shell=True) 

         # Registrar stdout/stderr
        stdout_text = (result.stdout or "").strip()
        stderr_text = (result.stderr or "").strip()

        # --- Registrar Resultados
        if result.returncode == 0:
            log_event("info", "Script de PowerShell completado exitosamente.", {"stdout": stdout_text})
            print(f"Adquisicion completada. Verifique {log_path} y {manifest_path}")
        else:
            log_event("error", "Fallo la ejecución del script de PowerShell.", {"stderr": stderr_text, "returncode": result.returncode})
            print(f"Error en la adquisición. Verifique {log_path}")
            
    except Exception as e:
        log_event("critical", "Error inesperado en el orquestador de Python.", {"exception": str(e)})
        print(f"Error crítico: {e}")
    finally:
        # cerrar y remover handler
        if log.handlers:
            try:
                log.handlers[0].close()
            except Exception:
                pass
            try:
                log.removeHandler(log.handlers[0])
            except Exception:
                pass

if __name__ == "__main__":
    main()