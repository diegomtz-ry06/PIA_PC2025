import json
import csv
import argparse
from datetime import datetime
from dateutil import parser, tz
import openai
from pathlib import Path


# Cargar API Key desde variable de entorno (buena práctica ética)

# ------------------------------------------------------------
# Función: Normalizar timestamp a UTC
# ------------------------------------------------------------
def normalize_to_utc(ts_string):
    try:
        dt = parser.parse(ts_string)
        return dt.astimezone(tz.UTC)
    except Exception:
        return None

# ------------------------------------------------------------
# Función: Cargar metadata
# ------------------------------------------------------------
def load_metadata(findings):
    with open(findings, "r", encoding="utf-8") as f:
        return json.load(f)

#----------------------------------------------------------
#Funcion: Cargar los jsonl
#----------------------------------------------------------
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

#-----------------------------------------------------------
# Funcion: Extraer timestamp
#------------------------------------------------------------
def extract_timestamp(metadata):
    """
    Busca cualquier campo timestamp dentro de metadata.
    """
    if not metadata:
        return None

    # Lista de posibles llaves
    possible_keys = [
        "timestamp_modified",
        "timestamp_created",
        "timestamp_accessed",
        "timestamp",
        "time",
        "date"
    ]

    for key in possible_keys:
        if key in metadata:
            return normalize_to_utc(metadata[key])

    return None
# ------------------------------------------------------------
# Función: Construir timeline
# ------------------------------------------------------------
def build_timeline(records):
    timeline = []

    for item in records:
        metadata = item.get("metadata", {})
        ts_utc = extract_timestamp(metadata)

        # Si no tiene timestamp, lo agregamos igual pero con marca especial
        if ts_utc is None:
            timeline.append({
                "timestamp_utc": "NO_TIMESTAMP",
                "event_type": metadata.get("type", "file_event"),
                "details": metadata.get("note", "Sin timestamp"),
                "source": item.get("filename", "unknown")
            })
            continue

        # Si tiene timestamp normal
        timeline.append({
            "timestamp_utc": ts_utc,
            "event_type": metadata.get("type", "file_event"),
            "details": metadata.get("note", ""),
            "source": item.get("filename", "unknown")
        })

    # Ordenar: los NO_TIMESTAMP van arriba
    def sort_key(x):
        return (x["timestamp_utc"] == "NO_TIMESTAMP", 
                x["timestamp_utc"] if x["timestamp_utc"] != "NO_TIMESTAMP" else datetime.min)

    timeline.sort(key=sort_key)

    return timeline

# ------------------------------------------------------------
# Función: Guardar timeline en CSV
# ------------------------------------------------------------
def save_csv(timeline,file):
    with open(file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp_utc", "event_type", "details", "source"])

        for row in timeline:
            writer.writerow([
                row["timestamp_utc"].isoformat(),
                row["event_type"],
                row["details"],
                row["source"]
            ])

# ------------------------------------------------------------
# Función: Resumen estadístico
# ------------------------------------------------------------
def generate_statistics(timeline):
    stats = {
        "total_events": len(timeline),
        "by_type": {}
    }

    for item in timeline:
        et = item["event_type"]
        stats["by_type"][et] = stats["by_type"].get(et, 0) + 1

    return stats

# ------------------------------------------------------------
# Función: Pedir resumen a la IA (sin metadatos sensibles)
# ------------------------------------------------------------
def request_ai_summary(stats):
    api_key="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"

   # Crear prompt para enviar a ChatGPT
    prompt = f"""
        Soy un analista de ciberseguridad, estoy analizando los metadatos de algunos archivos. \n
        Genera un resumen ejecutivo en markdown con la siguiente información que recolecte de los metadatos:\n {json.dumps(stats, indent=2)}\n
        No incluyas información sensible. \n
        No incluyas mas texto, solo necesito el resumen.
        """

    client = openai.OpenAI(api_key=api_key)

# Mostrar respuesta
    try:
        respuesta = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "user", "content": prompt}
            ]
        )
        return respuesta.choices[0].message.content
    except Exception as e:
        return f"Error al solicitar resumen a IA: {e}"

# ------------------------------------------------------------
# Guardar resumen en archivo MD
# ------------------------------------------------------------
def save_markdown(text,summary):
    with open(summary, "w", encoding="utf-8") as f:
        f.write(text)

# ------------------------------------------------------------
# MAIN
# ------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description='Análisis de Metadatos y Verificación DFIR')
    parser.add_argument('--case_dir', required=True, help='Directorio del caso (salida de Tarea 1) que contiene el manifiesto y los artefactos.')
    args = parser.parse_args()
    case_path = Path(args.case_dir).expanduser().resolve()

    log_path = case_path / 'analysis_log.jsonl'

    metadata_findings = case_path.parent / "evidence" /"metadata_findings.json"
    acquisition_log = case_path.parent / "evidence" /"acquisition_log.jsonl"
    analysis_log = case_path.parent  / "evidence" /"analysis_log.jsonl"
    pipeline_log = case_path.parent / "pipeline_log.jsonl"

    timeline_file = case_path / "timeline.csv"
    summary_file = case_path / "executive_summary.md"


    print("Cargando metadata...")

    records = []

    # metadata principal
    records += load_metadata(metadata_findings)

    # logs del caso DFIR
    records += load_jsonl(acquisition_log, "acquisition_log")
    records += load_jsonl(analysis_log, "analysis_log")
    records += load_jsonl(pipeline_log, "pipeline_log")

    print("Construyendo línea de tiempo...")
    timeline = build_timeline(records)

    print(f"Guardando timeline en {timeline_file}...")
    save_csv(timeline,timeline_file)

    print("Generando estadísticas...")
    stats = generate_statistics(timeline)

    print("Solicitando resumen ejecutivo a IA...")
    #summary = request_ai_summary(stats) -->Descomentar cuando este realmente listo todo lo demas
    summary = "hola"
    #print(f"Guardando resumen en {summary_file}...")
    #save_markdown(summary,summary_file)

    print("Tarea 3 completada.")

if __name__ == "__main__":
    main()