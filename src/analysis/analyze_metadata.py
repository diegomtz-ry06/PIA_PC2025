# -----------------------------------------------------------------------------
# Tarea 2: Verificación de Integridad y Extracción de Metadatos
# Este script:
# 1. Lee el 'manifest.csv' de una carpeta de caso.
# 2. Verifica el hash SHA256 de cada archivo contra el manifiesto.
# 3. Extrae metadatos (Autor, Fechas, GPS).
# 4. Guarda los hallazgos en 'metadata_findings.json'.
# 5. Registra su propia actividad en 'analysis_log.jsonl'.
# -----------------------------------------------------------------------------

# -----------------------------------------------------------------------------
# Tarea 2: Verificación de Integridad y Extracción de Metadatos (CORREGIDO)
# -----------------------------------------------------------------------------

import argparse
import logging
import json
import csv
import os
import sys
import hashlib
from datetime import datetime, timezone
from pathlib import Path

# Importar librerías de extracción
import exifread
from PyPDF2 import PdfReader
from docx import Document

# --- Configuración del Logger JSONL
log = logging.getLogger('dfir_analysis')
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

def verify_hash(filepath, expected_hash):
    """Calcula el SHA256 de un archivo y lo compara con el esperado, ignorando mayúsculas/minúsculas."""
    try:
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        
        found_hash = sha256_hash.hexdigest()
        
        # FIX: Estandarizar a minúsculas para comparación Case-Insensitive (ignorar mayúsculas/minúsculas)
        if found_hash.lower() == expected_hash.lower():
            return True, found_hash
        else:
            return False, found_hash
    except Exception as e:
        return False, str(e)

def extract_exif(filepath):
    """Extrae metadatos EXIF de imágenes JPG."""
    metadata = {}
    try:
        with open(filepath, 'rb') as f:
            tags = exifread.process_file(f, details=False)
            if 'EXIF DateTimeOriginal' in tags:
                metadata['timestamp_original'] = str(tags['EXIF DateTimeOriginal'])
            if 'Image Make' in tags:
                metadata['camera_make'] = str(tags['Image Make'])
            if 'Image Model' in tags:
                metadata['camera_model'] = str(tags['Image Model'])
            if 'GPS GPSLatitude' in tags and 'GPS GPSLongitude' in tags:
                metadata['gps_latitude'] = str(tags['GPS GPSLatitude'])
                metadata['gps_longitude'] = str(tags['GPS GPSLongitude'])
    except Exception as e:
        metadata['error'] = str(e)
    return metadata

def extract_pdf_meta(filepath):
    """Extrae metadatos de archivos PDF."""
    metadata = {}
    try:
        reader = PdfReader(filepath)
        info = reader.metadata
        if info.author:
            metadata['author'] = info.author
        if info.creator:
            metadata['creator_tool'] = info.creator
        if info.creation_date:
            # PyPDF2 devuelve un objeto de fecha/hora, lo convertimos a ISO
            metadata['timestamp_created'] = info.creation_date.isoformat()
        if info.modification_date:
            # PyPDF2 devuelve un objeto de fecha/hora, lo convertimos a ISO
            metadata['timestamp_modified'] = info.modification_date.isoformat()
    except Exception as e:
        metadata['error'] = str(e)
    return metadata

def extract_docx_meta(filepath):
    """Extrae metadatos de archivos DOCX."""
    metadata = {}
    try:
        doc = Document(filepath)
        props = doc.core_properties
        if props.author:
            metadata['author'] = props.author
        if props.last_modified_by:
            metadata['last_modified_by'] = props.last_modified_by
        if props.created:
            # docx devuelve un objeto datetime, lo convertimos a ISO
            metadata['timestamp_created'] = props.created.isoformat()
        if props.modified:
            # docx devuelve un objeto datetime, lo convertimos a ISO
            metadata['timestamp_modified'] = props.modified.isoformat()
    except Exception as e:
        metadata['error'] = str(e)
    return metadata

# ---------------------------------------------------------------------
# --- Función Principal (APLICACIÓN DEL FIX)
# ---------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='Análisis de Metadatos y Verificación DFIR')
    parser.add_argument('--case_dir', required=True, help='Directorio del caso (salida de Tarea 1) que contiene el manifiesto y los artefactos.')
    args = parser.parse_args()

    case_path = Path(args.case_dir).expanduser().resolve()
    manifest_path = case_path / 'manifest.csv'
    log_path = case_path / 'analysis_log.jsonl'
    findings_path = case_path / 'metadata_findings.json'

    # Configurar el logger para este caso
    fh = logging.FileHandler(log_path, encoding='utf-8')
    log.addHandler(fh)

    findings = []
    rows_to_process = []

    try:
        log_event("info", "Iniciando proceso de análisis y verificación.")
        
        if not manifest_path.exists():
            log_event("critical", "No se encontro manifest.csv. No se puede continuar.", {"path": str(manifest_path)})
            sys.exit(1)

        # FIX: Lectura robusta del manifiesto de PowerShell
        # 1. Usar 'utf-8-sig' para manejar el Byte Order Mark (BOM).
        # 2. Limpiar los fieldnames de comillas dobles y espacios.
        with open(manifest_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            
            if reader.fieldnames:
                original_fieldnames = reader.fieldnames
                
                # Lista de fieldnames limpios
                cleaned_fieldnames = [name.strip().strip('"').strip() for name in original_fieldnames]
                
                # Procesar las filas y normalizar las claves
                for row in reader:
                    normalized_row = {}
                    has_data = True
                    
                    for i, original_key in enumerate(original_fieldnames):
                        cleaned_key = cleaned_fieldnames[i]
                        # El valor se obtiene de la fila original y se limpia de espacios/comillas
                        value = (row.get(original_key) or '').strip().strip('"') 
                        normalized_row[cleaned_key] = value

                    # Verificación: Asegurar que los campos clave no estén vacíos
                    if normalized_row.get('FileName') and normalized_row.get('SHA256Hash'):
                        rows_to_process.append(normalized_row)
                    else:
                        log_event("warning", "Fila de manifiesto invalida (Faltan datos clave).", 
                                  {"row_data": normalized_row})
            else:
                log_event("warning", "El manifiesto CSV parece estar vacío o malformado (sin cabeceras).", {})


        # Iterar sobre las filas ya procesadas y normalizadas
        for row in rows_to_process:
            filename = row.get('FileName')
            expected_hash = row.get('SHA256Hash')
            
            # --- Lógica de Análisis ---
            
            filepath = case_path / filename
            if not filepath.exists():
                log_event("error", "Archivo del manifiesto no encontrado en la carpeta del caso.", {"file": filename})
                continue   


            # 1. Verificar Integridad
            is_valid, found_hash = verify_hash(filepath, expected_hash)
            log_extra = {"file": filename, "expected_hash": expected_hash, "found_hash": found_hash}
            
            if is_valid:
                log_event("info", "Verificación de hash exitosa.", log_extra)
            else:
                log_event("warning", "¡FALLA DE INTEGRIDAD DE HASH!", log_extra)

            # 2. Extraer Metadatos
            file_meta = {"filename": filename, "hash_verified": is_valid}
            ext = filepath.suffix.lower()

            if ext == '.jpg' or ext == '.jpeg':
                file_meta['metadata'] = extract_exif(filepath)
            elif ext == '.pdf':
                file_meta['metadata'] = extract_pdf_meta(filepath)
            elif ext == '.docx':
                file_meta['metadata'] = extract_docx_meta(filepath)
            elif ext == '.log':
                file_meta['metadata'] = {"type": "log_file", "note": "Análisis de contenido se realizará en Tarea 3."}
            else:
                file_meta['metadata'] = {"type": "unknown"}
            
            findings.append(file_meta)

        # 3. Guardar Hallazgos
        with open(findings_path, 'w', encoding='utf-8') as f:
            json.dump(findings, f, indent=4)
        
        log_event("info", "Analisis completado. Hallazgos guardados.", {"output_file": str(findings_path)})
        print(f"Analisis completado. Ver {findings_path} y {log_path}")

    except Exception as e:
        log_event("critical", "Error inesperado en el orquestador de analisis.", {"exception": str(e)})
        print(f"Error crítico: {e}")
    finally:
        # Cerrar el handler
        if log.handlers:
            try:
                log.handlers[0].close()
                log.removeHandler(log.handlers[0])
            except Exception:
                pass

if __name__ == "__main__":
    main()