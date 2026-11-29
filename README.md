# Distribución Exponencial y Distribución de Pareto

Proyecto final de Estadística — Universidad Tecnológica de Pereira (UTP), 2026.

**Autores:** Mariano Alejandro Orrego Zapata y Felipe Ladino.

## Contenido del repositorio

- `app_web/` — Aplicación web interactiva (HTML/CSS/JS + backend en Python sin librerías externas) para calcular, graficar, simular y comparar ambas distribuciones, incluyendo estimación por máxima verosimilitud (MLE) para Pareto.
  - `app_web/index.html` — Interfaz web.
  - `app_web/modelo_estadistico.py` — Motor de cálculo estadístico (biblioteca estándar de Python: `math` y `random`).
  - `app_web/api/` — Endpoints serverless en Python para despliegue en Vercel (`/api/exponencial`, `/api/pareto`, `/api/comparar`, `/api/estimar`, `/api/codigo`).
  - `app_web/servidor.py` e `app_web/iniciar_app.bat` — Ejecución local en `http://127.0.0.1:8050`.
- `Distribucion_Exponencial_y_Pareto_UTP_2026.pptx` — Presentación en PowerPoint.
- `Guion_Lectura_Exposicion.pdf` y `Guion_Lectura_Exposicion.md` — Guion de apoyo.
- `scripts_presentacion/` — Scripts de generación de gráficos y diapositivas.

## Ejecución local

Requiere Python 3.10 o superior (sin dependencias externas):

```bash
python app_web/servidor.py
```

En Windows también puede iniciarse con doble clic en `app_web/iniciar_app.bat`.
