import argparse
import logging
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
import csv

# --- Cargar variables de entorno
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# --- Importar OpenAI
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# --- Configuración del Logger
log = logging.getLogger('dfir_reporting')
log.setLevel(logging.INFO)

def log_event(level, message, extra_data=None):
    log_record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level.upper(),
        "module": "reporting",
        "message": message,
    }
    if extra_data:
        log_record.update(extra_data)
    
    if not log.handlers:
        print(json.dumps(log_record, ensure_ascii=False))
        return

    log.handlers[0].stream.write(json.dumps(log_record, ensure_ascii=False) + '\n')

def analyze_data_for_prompt(timeline_path, metadata_path):
    """
    Analiza tanto el timeline como los hallazgos de metadatos para crear
    un resumen rico en detalles para la IA.
    """
    summary_lines = []

    # Análisis de Integridad y Detalles de Archivos (metadata_findings.json)
    files_analyzed = []
    integrity_failures = []
    authors_found = set()
    detailed_artifacts = [] # Lista para enviar detalles específicos a la IA
    
    if metadata_path.exists():
        try:
            with open(metadata_path, 'r', encoding='utf-8') as f:
                findings = json.load(f)
                
            for item in findings:
                fname = item.get('filename', 'unknown')
                files_analyzed.append(fname)
                
                # Verificar integridad
                if item.get('hash_verified') is False:
                    integrity_failures.append(fname)
                
                # Extraer metadatos interesantes para el reporte
                meta = item.get('metadata', {})
                desc_parts = []
                
                if 'author' in meta:
                    authors_found.add(meta['author'])
                    desc_parts.append(f"Autor: {meta['author']}")
                if 'camera_model' in meta:
                    desc_parts.append(f"Cámara: {meta['camera_model']}")
                if 'gps_latitude' in meta:
                    desc_parts.append("Ubicación GPS detectada")
                
                if desc_parts or item.get('hash_verified') is False:
                    status = "CORRUPTO" if item.get('hash_verified') is False else "OK"
                    details = ", ".join(desc_parts) if desc_parts else "Sin metadatos extra"
                    detailed_artifacts.append(f"- {fname} [{status}]: {details}")

            # Construir el bloque de texto para la IA
            summary_lines.append("--- ESTADÍSTICAS Y EVIDENCIA ---")
            summary_lines.append(f"Total de archivos: {len(files_analyzed)}")
            summary_lines.append(f"Archivos con Hash FALLIDO: {len(integrity_failures)}")
            
            if integrity_failures:
                summary_lines.append(f"⚠️ ALERTA CRÍTICA: Se detectó manipulación en: {', '.join(integrity_failures)}")
            
            if authors_found:
                summary_lines.append(f"Autores identificados: {', '.join(authors_found)}")

            if detailed_artifacts:
                summary_lines.append("\nDetalle de Artefactos Relevantes:")
                summary_lines.extend(detailed_artifacts[:15]) # Limitamos a 15 para no saturar el prompt

        except Exception as e:
            log_event("error", "Error leyendo metadata findings", {"error": str(e)})

    # Análisis Temporal (timeline.csv)
    if timeline_path.exists():
        try:
            with open(timeline_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                events = list(reader)
                
                if events:
                    start = events[0].get('timestamp_utc', 'N/A')
                    end = events[-1].get('timestamp_utc', 'N/A')
                    summary_lines.append(f"\n--- ACTIVIDAD TEMPORAL ---")
                    summary_lines.append(f"Rango de actividad: {start} a {end}")
                    summary_lines.append(f"Eventos registrados: {len(events)}")
                    # Enviar los primeros y últimos eventos para contexto
                    summary_lines.append("Primeros eventos:")
                    for e in events[:3]:
                        summary_lines.append(f" - {e.get('timestamp_utc')}: {e.get('event_type')} en {e.get('source_file')}")
        except Exception as e:
            log_event("error", "Error leyendo timeline", {"error": str(e)})

    return "\n".join(summary_lines)

def load_prompt_template(base_dir):
    """Carga el prompt desde prompts/prompt_v1.json."""
    # Intentar rutas relativas comunes
    possible_paths = [
        base_dir / "prompts" / "prompt_v1.json",
        base_dir.parent / "prompts" / "prompt_v1.json",
        Path("prompts/prompt_v1.json").resolve()
    ]
    
    for p in possible_paths:
        if p.exists():
            with open(p, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data.get("template", "")
            
    raise FileNotFoundError(f"No se encontró prompt_v1.json.")

def call_ai_api(prompt_text):
    """Llamada a la API de IA."""
    api_key = os.getenv("OPENAI_API_KEY")
    
    if OPENAI_AVAILABLE and api_key:
        try:
            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Eres un experto analista forense digital."},
                    {"role": "user", "content": prompt_text}
                ],
                max_tokens=1000,
                temperature=0.4
            )
            return response.choices[0].message.content
        except Exception as e:
            log_event("error", "Fallo OpenAI", {"error": str(e)})
            return f"# Error\nNo se pudo conectar con la IA: {str(e)}"

    return (
        "# Reporte Simulado\n"
        "**Nota:** No se detectó API Key. Mostrando datos crudos enviados al prompt:\n\n"
        "```text\n" + prompt_text + "\n```"
    )

# --- Funcion Principal

def main():
    parser = argparse.ArgumentParser(description='Generador de Reportes con IA')
    parser.add_argument('--case_dir', required=True, help='Directorio del caso.')
    args = parser.parse_args()

    case_path = Path(args.case_dir).resolve()
    timeline_path = case_path / 'timeline.csv'
    metadata_path = case_path / 'metadata_findings.json'
    
    output_path = case_path / 'executive_summary.md'
    log_path = case_path / 'reporting_log.jsonl'

    fh = logging.FileHandler(log_path, encoding='utf-8')
    log.addHandler(fh)

    try:
        log_event("info", "Iniciando generación de reporte Profesional.")
        base_dir = Path(__file__).resolve().parents[2] 
        
        # 1. Cargar Template
        template = load_prompt_template(base_dir)

        # 2. Generar datos
        rich_data = analyze_data_for_prompt(timeline_path, metadata_path)
        
        if not rich_data:
            log_event("warning", "No se extrajeron datos para el reporte.")
        
        # 3. Construir Prompt
        final_prompt = template.replace("{datos_resumidos}", rich_data)

        # 4. Consultar IA
        log_event("info", "Consultando IA...", {"prompt_len": len(final_prompt)})
        report_content = call_ai_api(final_prompt)

        # 5. Guardar
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        log_event("info", "Reporte generado.", {"file": str(output_path)})
        print(f"Reporte Profesional generado en: {output_path}")

    except Exception as e:
        log_event("critical", "Error fatal en reporte.", {"error": str(e)})
        print(f"Error: {e}")
    finally:
        if log.handlers:
            log.handlers[0].close()

if __name__ == "__main__":
    main()