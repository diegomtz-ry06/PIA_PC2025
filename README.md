# Titulo del Proyecto 
DATA SENTINEL

# Descripción general del proyecto:
Este módulo simula un flujo completo de análisis forense digital: adquisición de evidencia simulada, verificación de integridad y generación de timeline con resumen automatizado. Las tareas se ejecutan en entornos controlados, promoviendo buenas prácticas de trazabilidad, automatización y documentación ética.

# Tareas propuestas:
# Tarea 1
 Título: Adquisición Simulada de Artefactos
 Propósito: Crear una herramienta que copie evidencia simulada (archivos de prueba) desde una ubicación controlada a una carpeta segura, registrando su metadata básica. Esto simula la fase de adquisición inicial en un proceso forense.
 Rol o área relacionada: DFIR (Digital Forensics and Incident Response)
 Entradas esperadas: Archivos simulados (.txt, .docx, .csv), rutas de origen y destino
 Salidas esperadas: Carpeta con artefactos adquiridos, log en .json con nombre, ruta, timestamp y hash SHA256
 Descripción del procedimiento: Se desarrollará un script en Python y PowerShell que recorra una carpeta de origen, copie los archivos a una carpeta segura y registre los metadatos relevantes. Se incluirá validación de existencia, timestamp de adquisición y cálculo de hash.
 Complejidad técnica: Automatización de adquisición, scripting multiplataforma, hashing, registro estructurado
 Controles éticos: Archivos simulados sin datos reales; ejecución en sandbox
 Dependencias: Python, PowerShell, hashlib, os, shutil

# Tarea 2
 Título: Extracción de Metadatos y Verificación de Integridad
 Propósito: Verificar que los archivos adquiridos no hayan sido alterados y extraer información útil como fechas, propietario y tipo de archivo. Esto permite validar la cadena de custodia y enriquecer el análisis.
 Rol o área relacionada: DFIR (Digital Forensics and Incident Response)
 Entradas esperadas: Archivos adquiridos, log de adquisición con hashes originales
 Salidas esperadas: Archivo .json con metadatos extraídos, log de verificación de integridad
 Descripción del procedimiento: Se utilizará Python para comparar los hashes actuales con los originales y extraer metadatos como fecha de creación, modificación, tamaño y tipo. Se generará un reporte estructurado para análisis posterior.
 Complejidad técnica: Hashing, parsing de metadatos, comparación estructurada, manejo de errores
 Controles éticos: Archivos simulados sin contenido sensible; ejecución en entorno controlado
 Dependencias: Python, os, stat, hashlib, json

# Tarea 3
 Título: Construcción de Timeline y Resumen con IA
 Propósito: Organizar los eventos encontrados en orden cronológico y generar un resumen explicativo accesible usando IA. Esto facilita la comprensión del incidente y la comunicación técnica.
 Rol o área relacionada: DFIR (Digital Forensics and Incident Response)
 Entradas esperadas: Metadatos extraídos, logs de adquisición y verificación
 Salidas esperadas: Timeline en .csv, resumen en .md generado por IA
 Descripción del procedimiento: Se procesarán los timestamps de los artefactos para construir una línea de tiempo en formato .csv. Luego, se usará un modelo de lenguaje para generar un resumen técnico que describa los eventos clave, posibles causas y recomendaciones.
 Complejidad técnica: Parsing temporal, ordenamiento cronológico, generación de texto con IA
 Controles éticos: Datos simulados; resumen generado sin inferencias sobre sistemas reales
 Dependencias: Python, pandas, modelo de lenguaje (local o API), datetime

# Intergrantes y roles de equipo:
*  1.	Diego Martinez @'(diegomtz-ry06)': Orquestador y Scripting PowerShell
*  2.	Daniel Diaz @'(DanDV-Hub)': Analista de Datos y Verificación
*  3.	Eduardo Tamez @'(LaloT39)': Constructor de Timeline y Reportes (IA)

# Declaración ética y legal
Este proyecto se desarrollará exclusivamente con datos sintéticos o simulados. No se utilizarán datos reales, credenciales privadas ni información sensible. Todos los experimentos se ejecutarán en entornos controlados. 
El equipo se compromete a documentar cualquier riesgo ético y aplicar medidas de mitigación adecuadas. 

# Estructura inicial del repositorio 
/src         # Scripts y configuraciones técnicas 
/docs        # Documentación técnica y manuales 
/examples    # Logs, correos y artefactos simulados 
/proposals   # Propuesta técnica inicial 
/tests       # Pruebas unitarias y funcionales 
/prompts     # Plantillas y configuraciones iniciales 
README.md    # Descripción básica del proyecto 

# Evidencia de colaboración inicial
- Commits (Diego-Tarea1, Daniel-Tarea2 y Eduardo-Tarea3)
- Issues  (reuniones periodicas)
