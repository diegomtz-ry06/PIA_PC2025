# -----------------------------------------------------------------------------
# Tarea 3: Reporte IA - Generación de Resumen Ejecutivo
# -----------------------------------------------------------------------------
import argparse
import os
from pathlib import Path
from datetime import datetime, timezone
import openai
import sys
import json

def log_event(level, message, extra_data=None):
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level.upper(),
        "module": "reporting",
        "message": message,
    }
    if extra_data:
        record.update(extra_data)
    print(json.dumps(record, ensure_ascii=False))

def main():
    parser = argparse.ArgumentParser(description="Generar reporte ejecutivo con IA")
    parser.add_argument("--case_dir", required=True, help="Directorio del caso con timeline y metadata")
    args = parser.parse_args()

    case_path = Path(args.case_dir).expanduser().resolve()
    timeline_file = case_path / "timeline.csv"
    findings_file = case_path / "metadata_findings.json"
    summary_file = case_path / "executive_summary.md"

    # --- Evitar llamada si ya existe el resumen ---
    if summary_file.exists():
        log_event("info", "Resumen ya existe. No se generó nueva llamada a la API.", {"output_file": str(summary_file)})
        return

    # --- Leer hallazgos ---
    timeline_data = timeline_file.read_text(encoding="utf-8") if timeline_file.exists() else ""
    findings_data = findings_file.read_text(encoding="utf-8") if findings_file.exists() else ""

    # --- Construir prompt ---
    prompt = f"""
Eres un analista forense digital. Tu tarea es generar un **informe ejecutivo** claro y entendible para audiencias no técnicas, basado en la evidencia adquirida y analizada.

Por favor organiza el informe en las siguientes secciones:

1. **Contexto del Caso**
2. **Evidencia Adquirida**
3. **Verificación de Integridad**
4. **Timeline de Eventos**
5. **Conclusiones Ejecutivas**

Usa un tono profesional, conciso y orientado a la toma de decisiones.
---
Timeline extraído:
{timeline_data}

Metadatos extraídos:
{findings_data}
"""

    # --- Cargar API Key ---
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        api_key_file = Path(__file__).parent.parent / "apikey.txt"
        if api_key_file.exists():
            api_key = api_key_file.read_text(encoding="utf-8").strip()
        else:
            log_event("error", "No se encontró la API Key. Configura OPENAI_API_KEY o crea apikey.txt")
            return

    # --- Llamada única a la API ---
    try:
        client = openai.OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Eres un analista forense que redacta informes ejecutivos claros y concisos."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        summary_text = response.choices[0].message.content
        summary_file.write_text(summary_text, encoding="utf-8")
        log_event("info", "Resumen generado exitosamente.", {"output_file": str(summary_file)})
    except Exception as e:
        log_event("error", "Error al generar resumen con la API.", {"exception": str(e)})

if __name__ == "__main__":
    main()
