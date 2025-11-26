import json
import csv
import argparse
from datetime import datetime, timezone
from dateutil import parser, tz
from pathlib import Path
import logging
import sys

# --- Configuración del Logger ---
log = logging.getLogger('dfir_timeline')
log.setLevel(logging.INFO)

def log_event(level, message, extra_data=None):
    log_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level.upper(),
        "module": "timeline",
        "message": message,
    }
    if extra_data:
        log_record.update(extra_data)
    
    # Si no hay configuración de archivo (handler), imprimir en consola
    if not log.handlers:
        print(json.dumps(log_record, ensure_ascii=False))
        return
    
    log.handlers[0].stream.write(json.dumps(log_record, ensure_ascii=False) + '\n')

# --- Funciones de Utilidad ---

def normalize_to_utc(ts_string):
    """Convierte cualquier string de fecha a objeto datetime en UTC."""
    try:
        if not ts_string: return None
        dt = parser.parse(ts_string)

        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=tz.UTC)
        return dt.astimezone(tz.UTC)
    except Exception:
        return None

def load_metadata(findings_path):
    """Carga el archivo JSON de hallazgos."""
    if not findings_path.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {findings_path}")
        
    with open(findings_path, "r", encoding="utf-8") as f:
        return json.load(f)

def extract_timestamp(metadata):
    """Busca y extrae todas las fechas posibles de los metadatos."""
    if not metadata:
        return []

    # Lista de prioridad de llaves de fecha
    possible_keys = [
        "timestamp_original",
        "timestamp_created", 
        "timestamp_modified",
        "timestamp_accessed",
        "CreationDate",
        "ModDate"
    ]

    ts_list = []
    for key in possible_keys:
        if key in metadata:
            ts = normalize_to_utc(metadata[key])
            if ts:
                ts_list.append((key, ts))
    return ts_list

def build_timeline(records):
    """Crea una lista plana de eventos ordenados cronológicamente."""
    timeline = []

    for item in records:
        filename = item.get("filename", "unknown")
        metadata = item.get("metadata", {})
        
        # Si hubo error en la extracción previa, registrarlo pero sin fecha
        if "error" in metadata:
            continue 

        ts_entries = extract_timestamp(metadata)

        # Caso A: No se encontraron fechas en los metadatos
        if not ts_entries:
            continue

        # Caso B: Se encontraron fechas, crear un evento por cada una
        for ts_key, ts_value in ts_entries:
            timeline.append({
                "timestamp_utc": ts_value,
                "timestamp_source": ts_key, # Ej: timestamp_created
                "event_type": "Metadata Artifact",
                "details": f"Metadato extraído de {filename}",
                "source_file": filename
            })

    # Ordenar cronológicamente
    timeline.sort(key=lambda x: x["timestamp_utc"])

    return timeline

def save_csv(timeline, output_file):
    """Guarda la línea de tiempo en CSV."""
    if not timeline:
        return

    with open(output_file, "w", newline="", encoding="utf-8") as f:
        # Definir columnas
        fieldnames = ["timestamp_utc", "timestamp_source", "event_type", "details", "source_file"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        writer.writeheader()
        for row in timeline:
            # Convertir objeto datetime a string ISO para el CSV
            row_copy = row.copy()
            row_copy["timestamp_utc"] = row["timestamp_utc"].isoformat()
            writer.writerow(row_copy)

# --- MAIN ---

def main():
    parser = argparse.ArgumentParser(description='Generador de Timeline DFIR')
    parser.add_argument('--case_dir', required=True, help='Directorio donde se encuentran los hallazgos (evidence).')
    args = parser.parse_args()
    
    # Resolver rutas
    evidence_path = Path(args.case_dir).expanduser().resolve()
    
    # Archivos de entrada y salida
    metadata_findings_path = evidence_path / "metadata_findings.json"
    timeline_file = evidence_path / "timeline.csv"
    
    # Log propio para esta tarea
    log_path = evidence_path / 'timeline_log.jsonl'
    
    # Configurar FileHandler
    fh = logging.FileHandler(log_path, encoding='utf-8')
    log.addHandler(fh)

    try:
        log_event("info", "Iniciando construcción de Timeline.", {"input": str(metadata_findings_path)})

        # 1. Cargar datos
        if not metadata_findings_path.exists():
            log_event("critical", "No se encontró el archivo de hallazgos.", {"path": str(metadata_findings_path)})
            sys.exit(1)
            
        records = load_metadata(metadata_findings_path)
        log_event("info", f"Metadatos cargados: {len(records)} registros.")

        # 2. Procesar y ordenar
        timeline = build_timeline(records)
        
        if not timeline:
            log_event("warning", "No se encontraron eventos con fecha para el timeline.")
        else:
            log_event("info", f"Eventos procesados y ordenados: {len(timeline)}")

        # 3. Guardar
        save_csv(timeline, timeline_file)
        log_event("info", "Timeline guardado exitosamente.", {"output": str(timeline_file)})
        
        print(f"Timeline generado: {timeline_file}")

    except Exception as e:
        log_event("critical", "Error crítico en Tarea 3.", {"error": str(e)})
        print(f"Error: {e}")
    finally:
        if log.handlers:
            log.handlers[0].close()

if __name__ == "__main__":
    main()