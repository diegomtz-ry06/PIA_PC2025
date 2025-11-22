import json
import csv
import argparse
from datetime import datetime, timezone
from dateutil import parser, tz
import openai
from pathlib import Path
import logging

log = logging.getLogger('eto_summary')
log.setLevel(logging.INFO)

def log_event(level, message, extra_data=None):
    log_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level.upper(),
        "module": "analysis",
        "message": message,
    }
    if extra_data:
        log_record.update(extra_data)
    
    if not log.handlers:
        print(json.dumps(log_record, ensure_ascii=False)) # FIX: ensure_ascii
        return
    
    # FIX: ensure_ascii=False para evitar caracteres unicode escapados (\u00e1)
    log.handlers[0].stream.write(json.dumps(log_record, ensure_ascii=False) + '\n')

#  Normalizar timestamp a UTC
def normalize_to_utc(ts_string):
    try:
        dt = parser.parse(ts_string)
        return dt.astimezone(tz.UTC)
    except Exception:
        return None

#  Cargar metadata
def load_metadata(findings):
    with open(findings, "r", encoding="utf-8") as f:
        return json.load(f)

#  Cargar los jsonl
def load_jsonl(path, source_label):
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                data = json.loads(line)
                records.append({
                    "filename": source_label,
                    "metadata": data
                })
            except:
                continue
    return records

#  Extraer timestamp
def extract_timestamp(metadata):
    if not metadata:
        return []

    possible_keys = [
        "timestamp_modified",
        "timestamp_created",
        "timestamp_accessed",
        "timestamp",
        "time",
        "date"
    ]

    ts_list = []

    for key in possible_keys:
        if key in metadata:
            ts = normalize_to_utc(metadata[key])
            if ts:
                ts_list.append((key, ts))

    return ts_list

#  Construir timeline
def build_timeline(records):
    timeline = []

    for item in records:
        metadata = item.get("metadata", {})
        ts_entries = extract_timestamp(metadata)

        # Si no hay ningún timestamp
        if not ts_entries:
            timeline.append({
                "timestamp_utc": "NO_TIMESTAMP",
                "timestamp_type": "none",
                "event_type": metadata.get("type", "file_event"),
                "details": metadata.get("note", "Sin timestamp"),
                "source": item.get("filename", "unknown")
            })
            continue

        # Si hay uno o más timestamps
        for ts_key, ts_value in ts_entries:
            timeline.append({
                "timestamp_utc": ts_value,
                "timestamp_type": ts_key,
                "event_type": metadata.get("type", "file_event"),
                "details": metadata.get("note", ""),
                "source": item.get("filename", "unknown")
            })

    # Ordenar cronológicamente
    def sort_key(x):
        if x["timestamp_utc"] == "NO_TIMESTAMP":
            return (True, datetime.min)
        return (False, x["timestamp_utc"])

    timeline.sort(key=sort_key)

    return timeline

#  Guardar timeline en CSV
def save_csv(timeline,file):
    with open(file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp_utc", "timestamp_type", "event_type", "details", "source"])

        for row in timeline:
            ts = row["timestamp_utc"]
            if ts == "NO_TIMESTAMP":
                ts_out = "NO_TIMESTAMP"
            else:
                ts_out = ts.isoformat()

            writer.writerow([
                ts_out,
                row["timestamp_type"],
                row["event_type"],
                row["details"],
                row["source"]
            ])

# MAIN
def main():
    parser = argparse.ArgumentParser(description='Análisis de Metadatos y Verificación DFIR')
    parser.add_argument('--case_dir', required=True, help='Directorio del caso (salida de Tarea 1) que contiene el manifiesto y los artefactos.')
    args = parser.parse_args()
    case_path = Path(args.case_dir).expanduser().resolve()

    metadata_findings = case_path.parent / "evidence" /"metadata_findings.json"
    timeline_file = case_path / "timeline.csv"
    summary_file = case_path / "executive_summary.md"

    log_path = case_path / 'analysis_log.jsonl'
    fh = logging.FileHandler(log_path, encoding='utf-8')
    log.addHandler(fh)

    try:
        # metadata principal
        records = load_metadata(metadata_findings)

        log_event("info", "Construyendo la linea del tiempo")
        timeline = build_timeline(records)
        if not timeline:
            log_event("error","No se pudo generar la linea del tiempo")
        
        log_event("info", f"Se guardo la linea de tiempo en {timeline_file}")
        save_csv(timeline,timeline_file)

        log_event("info","Tarea 3a completada.")
    except Exception as e:
        log_event("error", f"No se pudo completar la Tarea 3, error:{e}")
if __name__ == "__main__":
    main()