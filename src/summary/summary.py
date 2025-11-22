# -----------------------------------------------------------------------------
# Tarea 3a: Construcción de Timeline Técnico
# -----------------------------------------------------------------------------
import argparse
import json
import csv
from pathlib import Path
from datetime import datetime

def main():
    parser = argparse.ArgumentParser(description="Construcción de Timeline Técnico")
    parser.add_argument("--case_dir", required=True, help="Directorio del caso con metadata_findings.json")
    args = parser.parse_args()

    case_path = Path(args.case_dir).expanduser().resolve()
    findings_file = case_path / "metadata_findings.json"
    timeline_file = case_path / "timeline.csv"

    if not findings_file.exists():
        print(f"No se encontró {findings_file}")
        return

    # Leer hallazgos
    findings = json.loads(findings_file.read_text(encoding="utf-8"))

    # Crear timeline a partir de metadatos
    timeline_rows = []
    for item in findings:
        filename = item.get("filename")
        metadata = item.get("metadata", {})

        # Buscar fechas relevantes
        for key in ["timestamp_original", "timestamp_created", "timestamp_modified"]:
            if key in metadata:
                timeline_rows.append({
                    "file": filename,
                    "event": key,
                    "timestamp": metadata[key]
                })

    # Ordenar cronológicamente
    def parse_date(ts):
        try:
            dt = datetime.fromisoformat(ts)
            # Si tiene zona horaria, convertir a naive UTC
            if dt.tzinfo is not None:
                dt = dt.astimezone().replace(tzinfo=None)
            return dt
        except Exception:
            return None

    # Ordenar cronológicamente, colocando los inválidos al final
    timeline_rows.sort(
        key=lambda x: parse_date(x["timestamp"]) or datetime.max
    )

    # Guardar en CSV
    with open(timeline_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "event", "timestamp"])
        writer.writeheader()
        writer.writerows(timeline_rows)

    print(f"Timeline generado en: {timeline_file}")

if __name__ == "__main__":
    main()
