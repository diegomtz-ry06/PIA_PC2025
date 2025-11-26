import argparse
import logging
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
import csv

# --- Cargar variables de entorno ---
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# --- Importar OpenAI ---
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# --- Configuración del Logger ---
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

    # 1. Análisis de Integridad y Archivos (metadata_findings.json)
    files_analyzed = []
    integrity_failures = []
    authors_found = set()
    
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
                
                # Extraer autores si existen
                meta = item.get('metadata', {})
                if 'author' in meta:
                    authors_found.add(meta['author'])
                
            summary_lines.append(f"--- ESTADÍSTICAS DE EVIDENCIA ---")
            summary_lines.append(f"Total de archivos analizados: {len(files_analyzed)}")
            summary_lines.append(f"Archivos con Falla de Integridad (Hash Mismatch): {len(integrity_failures)}")
            if integrity_failures:
                summary_lines.append(f"⚠️ ALERTA: Los siguientes archivos presentan corrupción o modificación: {', '.join(integrity_failures)}")
            else:
                summary_lines.append(f"✅ Integridad: Todos los hashes verificados correctamente.")
            
            if authors_found:
                summary_lines.append(f"Autores/Usuarios detectados en metadatos: {', '.join(authors_found)}")
                
            summary_lines.append(f"Lista de archivos relevantes: {', '.join(files_analyzed[:10])}...") # Listar primeros 10

        except Exception as e:
            log_event("error", "Error leyendo metadata findings", {"error": str(e)})

    # 2. Análisis Temporal (timeline.csv)
    if timeline_path.exists():
        try:
            with open(timeline_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                events = list(reader)
                
                if events:
                    start = events[0].get('timestamp_utc', 'N/A')
                    end = events[-1].get('timestamp_utc', 'N/A')
                    summary_lines.append(f"\n--- ACTIVIDAD TEMPORAL ---")
                    summary_lines.append(f"Rango de actividad: Desde {start} hasta {end}")
                    summary_lines.append(f"Total de eventos cronológicos: {len(events)}")
                    summary_lines.append(f"Primer evento registrado: {events[0].get('details', '')} en {start}")
                    summary_lines.append(f"Último evento registrado: {events[-1].get('details', '')} en {end}")
        except Exception as e:
            log_event("error", "Error leyendo timeline", {"error": str(e)})

    return "\n".join(summary_lines)

def load_prompt_template(base_dir):
    """Carga el prompt desde prompts/prompt_v1.json de forma robusta."""
    # Intentar varias rutas para encontrar el prompt
    possible_paths = [
        base_dir / "prompts" / "prompt_v1.json",
        base_dir.parent / "prompts" / "prompt_v1.json",
        Path("prompts/prompt_v1.json").resolve()
    ]
    
    for path in possible_paths:
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data.get("template", "")
            
    raise FileNotFoundError("No se encontró prompt_v1.json en ninguna ruta esperada.")

def call_ai_api(prompt_text):
    """Llamada a la API de IA."""
    api_key = os.getenv("OPENAI_API_KEY")
    
    if OPENAI_AVAILABLE and api_key:
        try:
            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Eres un experto forense digital."},
                    {"role": "user", "content": prompt_text}
                ],
                max_tokens=1000, # Aumentamos tokens para reporte más largo
                temperature=0.4  # Menor temperatura para ser más preciso
            )
            return response.choices[0].message.content
        except Exception as e:
            log_event("error", "Fallo OpenAI", {"error": str(e)})
            return f"# Error de Generación\n\nNo se pudo conectar con la IA: {str(e)}"

    return (
        "# 📄 Informe Forense (Simulado)\n\n"
        "**Nota:** Sin conexión a OpenAI. Mostrando datos crudos.\n\n"
        "## Resumen de Datos\n"
        f"```text\n{prompt_text}\n```"
    )

def main():
    parser = argparse.ArgumentParser(description='Generador de Reportes con IA')
    parser.add_argument('--case_dir', required=True, help='Directorio del caso.')
    args = parser.parse_args()

    case_path = Path(args.case_dir).resolve()
    
    # Archivos de entrada
    timeline_path = case_path / 'timeline.csv'
    metadata_path = case_path / 'metadata_findings.json'
    
    # Archivos de salida
    output_path = case_path / 'executive_summary.md'
    log_path = case_path / 'reporting_log.jsonl'

    # Configurar Logger
    fh = logging.FileHandler(log_path, encoding='utf-8')
    log.addHandler(fh)

    try:
        log_event("info", "Iniciando generación de reporte Profesional.")

        base_dir = Path(__file__).resolve().parents[2] 
        
        # 1. Cargar Template
        template = load_prompt_template(base_dir)

        # 2. Generar datos enriquecidos (Metadata + Timeline)
        rich_data = analyze_data_for_prompt(timeline_path, metadata_path)
        log_event("info", "Datos recolectados para el prompt.", {"data_length": len(rich_data)})

        # 3. Construir Prompt final
        final_prompt = template.replace("{datos_resumidos}", rich_data)

        # 4. Consultar IA
        log_event("info", "Consultando IA...")
        report_content = call_ai_api(final_prompt)

        # 5. Guardar
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        log_event("info", "Reporte generado exitosamente.", {"file": str(output_path)})
        print(f"Reporte Profesional generado en: {output_path}")

    except Exception as e:
        log_event("critical", "Error fatal en reporte.", {"error": str(e)})
        print(f"Error: {e}")
    finally:
        if log.handlers:
            log.handlers[0].close()

if __name__ == "__main__":
    main()