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
from datetime import datetime

# --- Configuración del Logger JSONL ---

# Define un logger global
log = logging.getLogger('dfir_acquisition')
log.setLevel(logging.INFO)

# Función simple para formatear y registrar en JSON
def log_event(level, message, extra_data=None):
    """Registra un evento en formato JSONL."""
    log_record = {
        "timestamp": datetime.utcnow().isoformat() + 'Z',
        "level": level.upper(),
        "module": "acquisition",
        "message": message,
    }
    if extra_data:
        log_record.update(extra_data)
    
    # Escribe el registro JSON en una línea
    log.handlers[0].stream.write(json.dumps(log_record) + '\n')

# -----------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='Orquestador de Adquisición DFIR')
    parser.add_argument('--source', required=True, help='Directorio "fuente" simulado para adquirir artefactos.')
    parser.add_argument('--destination', required=True, help='Directorio "destino" para guardar la evidencia.')
    args = parser.parse_args()

    # Asegurar que el directorio de destino exista
    os.makedirs(args.destination, exist_ok=True)
    
    # Configurar el FileHandler para el archivo .jsonl
    log_path = os.path.join(args.destination, 'acquisition_log.jsonl')
    fh = logging.FileHandler(log_path, encoding='utf-8')
    log.addHandler(fh)

    try:
        # --- Preparar la llamada a Subprocess ---
        log_event("info", "Iniciando proceso de adquisición.")

        # Construir la ruta al script de PowerShell (asumiendo que está en /scripts)
        # __file__ es run_acquisition.py -> /src/acquisition/
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        script_path = os.path.join(base_dir, 'scripts', 'acquire_artifacts.ps1')

        if not os.path.exists(script_path):
            log_event("error", "Script de PowerShell no encontrado.", {"path": script_path})
            sys.exit(1)

        manifest_path = os.path.join(args.destination, 'manifest.csv')

        # Comando para ejecutar PowerShell
        command = [
            'powershell.exe',
            '-ExecutionPolicy', 'Bypass',
            '-File', script_path,
            '-SourcePath', args.source,
            '-DestinationPath', args.destination,
            '-ManifestPath', manifest_path
        ]

        log_event("info", "Ejecutando script PowerShell...", {"command": " ".join(command)})

        # --- Ejecutar el script ---
        result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', shell=True)

        # --- Registrar Resultados ---
        if result.returncode == 0:
            log_event("info", "Script de PowerShell completado exitosamente.", {"stdout": result.stdout.strip()})
            print(f"Adquisición completada. Verifique {log_path} y {manifest_path}")
        else:
            log_event("error", "Falló la ejecución del script de PowerShell.", {"stderr": result.stderr.strip()})
            print(f"Error en la adquisición. Verifique {log_path}")
            
    except Exception as e:
        log_event("critical", "Error inesperado en el orquestador de Python.", {"exception": str(e)})
        print(f"Error crítico: {e}")
    finally:
        if log.handlers:
            log.handlers[0].close()
            log.removeHandler(log.handlers[0])

if __name__ == "__main__":
    main()