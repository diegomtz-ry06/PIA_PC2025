# DATA SENTINEL

## Descripción General:
Este repositorio contiene el Proyecto Integrador de Aprendizaje (PIA) para la materia de Programación para Ciberseguridad. El objetivo es desarrollar un conjunto de herramientas de software, utilizando **Python** y **PowerShell**, para automatizar las tareas iniciales de una investigación de Respuesta a Incidentes y Forense Digital (DFIR).

El proyecto simulará la **adquisición** de artefactos digitales de un sistema (sintético), verificará su **integridad** mediante hashing, **analizará** los archivos para extraer metadatos clave (como timestamps, autores y geolocalización) y **construirá** una línea de tiempo cronológica de los eventos. Finalmente, utilizará una **API de Inteligencia Artificial (Gemini)** para generar un resumen ejecutivo de los hallazgos.

---

## Estado del Proyecto

**Fase Actual:** 1er Entregable - Propuesta Técnica Inicial.

## Intergrantes y roles de equipo:
**[Diego Martinez] @diegomtz-ry06** | **Orquestador y Scripting PowerShell:** Desarrollo del script de adquisición (`.ps1`), integración `subprocess`, gestión del repositorio y estructura base.
**[Daniel Diaz] @DanDV-Hub** | **Analista de Datos y Verificación:** Desarrollo del script de análisis (`analyze_metadata.py`), implementación de `hashlib`, e integración de librerías de extracción (`ExifRead`, `PyPDF2`, `python-docx`).
**[Eduardo Tamez] @LaloT39** | **Constructor de Timeline y Reportes (IA):** Desarrollo del script de timeline (`build_timeline.py`), normalización de timestamps (con `dateutil`), integración con API de IA y generación de reportes (`.csv`, `.md`).

---

# Estructura del repositorio 
/src         # Scripts y configuraciones técnicas 
/docs        # Documentación técnica y manuales 
/examples    # Logs, correos y artefactos simulados 
/proposals   # Propuesta técnica inicial 
/tests       # Pruebas unitarias y funcionales 
/prompts     # Plantillas y configuraciones iniciales 
README.md    # Descripción básica del proyecto 

```
.
├── /docs/ # Documentación y entregables MD
├── /examples/ # Evidencia de ejecución, logs de salida
├── /proposals/ # Propuesta técnica
│ └── propuesta.md
├── /scripts/ # Scripts auxiliares (PowerShell, Bash)
├── /src/ # Código fuente Python
│ ├── /acquisition/ # Tarea 1
│ ├── /analysis/ # Tarea 2
│ └── /reporting/ # Tarea 3
├── .gitignore
└── README.md # Descripción básica del proyecto
```

---

## Declaración Ética y Legal

Este proyecto se desarrollará exclusivamente con datos sintéticos o simulados. No se utilizarán datos reales, credenciales privadas ni información sensible. Todos los experimentos se ejecutarán en entornos controlados (Máquinas Virtuales o directorios aislados). El equipo se compromete a documentar cualquier riesgo ético y aplicar medidas de mitigación adecuadas, siguiendo las buenas prácticas de la industria de ciberseguridad.

---

## Enlaces a Entregables

* **1er Entregable:** [Propuesta Técnica](/proposals/propuesta.md)
* **2do Entregable:** [MVP Funcional (TBD)](/docs/entregable_2.md)
* **3er Entregable:** [Integración Parcial y Plan de IA (TBD)](/docs/entregable_3.md)
* **4to Entregable:** [Proyecto Casi Completo (TBD)](/docs/entregable_4.md)
* **Entrega Final:** [Reporte Final (TBD)](/docs/reporte_final.md)
