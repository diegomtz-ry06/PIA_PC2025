# DATA SENTINEL

## Descripción General:
Este repositorio contiene el Proyecto Integrador de Aprendizaje (PIA) para la materia de Programación para Ciberseguridad. El objetivo es desarrollar un conjunto de herramientas de software, utilizando **Python** y **PowerShell**, para automatizar las tareas iniciales de una investigación de Respuesta a Incidentes y Forense Digital (DFIR).

El proyecto simulará la **adquisición** de artefactos digitales de un sistema (sintético), verificará su **integridad** mediante hashing, **analizará** los archivos para extraer metadatos clave (como timestamps, autores y geolocalización) y **construirá** una línea de tiempo cronológica de los eventos. Finalmente, utilizará una **API de Inteligencia Artificial (Chat GPT)** para generar un resumen ejecutivo de los hallazgos.

---

## Estado del Proyecto

<!--**Fase Actual:** 2do Entregable - MVP Funcional Parcial (Tarea 1 Completada). -->
<!--**Fase Actual:** 3er Entregable - Integración Parcial y Plan de IA (Tareas 1 y 2 integradas). -->
<!--**Fase Actual:** 4to Entregable - Proyecto Casi Completo (Flujo completo funcional con IA integrada).-->
**Fase Actual:** Todos los entregables completos - Proyecto Completo y Funcional.

---

## ⚙️ Requisitos e Instalación

1.  **Python 3.8+** y **PowerShell 5+**.
2.  Instalar dependencias:
    ```bash
    pip install python-dotenv openai python-dateutil exifread PyPDF2 python-docx
    ```
3.  **Configuración de IA (Opcional pero recomendada):**
    * Crea un archivo llamado `.env` en la carpeta raíz.
    * Agrega tu clave de API de OpenAI: `OPENAI_API_KEY=sk-proj-...`
    * *Nota:* Si no configuras esto, el sistema generará un reporte simulado sin usar créditos.

---

## Intergrantes y roles de equipo:

| Integrante | Rol o responsabilidad |
| :--- | :--- |
|**Diego Martinez [@diegomtz-ry06](https://github.com/diegomtz-ry06)** | **Orquestador y Scripting PowerShell:** Desarrollo del script de adquisición (`.ps1`), integración `subprocess`, gestión del repositorio y estructura base.|
|**Daniel Diaz [@DanDV-Hub](https://github.com/DanDV-Hub)** | **Analista de Datos y Verificación:** Desarrollo del script de análisis (`analyze_metadata.py`), implementación de `hashlib`, e integración de librerías de extracción (`ExifRead`, `PyPDF2`, `python-docx`).|
|**Eduardo Tamez [@LaloT39](https://github.com/LaloT39)** | **Constructor de Timeline y Reportes (IA):** Desarrollo del script de timeline (`build_timeline.py`), normalización de timestamps (con `dateutil`), integración con API de IA y generación de reportes (`.csv`, `.md`).|


---

# Estructura del repositorio 

```plaintext
/
├── /docs/ # Documentación y entregables MD
│ ├── entregable_2.md
│ ├── entregable_3.md
│ ├── entregable_4.md
│ ├── ai_plan.md
│ └── reporte_final.md
├── /examples/ # Evidencia de ejecución, logs de salida
│ └── /caso_001/
│ └── /caso_002/
│ ├── /caso_003/
| ├── /caso_004/
| ├── /caso_005/
├── /proposals/ # Propuesta técnica inicial
│ └── propuesta.md
├── /prompts/ # Plantillas de prompts para IA
│ └── prompt_v1.json
├── /scripts/ # Scripts de shell
│ └── acquire_artifacts.ps1
├── /src/ # Código fuente principal de Python
│ ├── /acquisition/ # Tarea 1
│ │ └── run_acquisition.py
│ ├── /analysis/ # Tarea 2
│ │ └── analyze_metadata.py
│ ├── /timeline/ # Tarea 3a
│ │ └── timeline.py
│ ├── /reporting/ # Tarea 3b
│ │ └── report_ai.py
│ └── run_pipeline.py 
├── .gitignore
├── README.md # Este archivo
└── requirements.txt
```

---

## Declaración Ética y Legal

Este proyecto se desarrollará exclusivamente con datos sintéticos o simulados. No se utilizarán datos reales, credenciales privadas ni información sensible. Todos los experimentos se ejecutarán en entornos controlados (Máquinas Virtuales o directorios aislados). El equipo se compromete a documentar cualquier riesgo ético y aplicar medidas de mitigación adecuadas, siguiendo las buenas prácticas de la industria de ciberseguridad.

---

## Enlaces a Entregables

* **1er Entregable:** [Propuesta Técnica](/proposals/propuesta.md)
* **2do Entregable:** [MVP Funcional](/docs/entregable_2.md)
* **3er Entregable:** [Integración Parcial y Plan de IA](/docs/entregable_3.md)
* **4to Entregable:** [Proyecto Casi Completo](/docs/entregable_4.md)
* **Entrega Final:** [Reporte Final](/docs/reporte_final.md)
