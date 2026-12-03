# Distribución Exponencial y Distribución de Pareto

Proyecto final de Estadística — Universidad Tecnológica de Pereira (UTP), 2026.

**Autores:** Mariano Alejandro Orrego Zapata y Felipe Ladino.

- **Aplicación web en vivo:** https://distribucion-exponencial-pareto.vercel.app
- **Repositorio GitHub:** https://github.com/Marianoorrego/distribucion-exponencial-pareto

## Contenido del proyecto

- `app_web/modelo_estadistico.py` — Motor estadístico en Python puro (solo `math` y `random` de la biblioteca estándar).
- `app_web/consola_estadistica.py` e `app_web/iniciar_consola.bat` — Programa interactivo en consola compatible con el Narrador de Windows, NVDA y JAWS (con opción de voz hablada nativa de Windows).
- `app_web/index.html`, `app_web/servidor.py` e `app_web/iniciar_app.bat` — Interfaz web accesible (ARIA, navegación por teclado, etiquetas dinámicas en gráficas y lectura por voz) ejecutable en local o desplegada en Vercel mediante `app_web/api/`.
- `Distribucion_Exponencial_y_Pareto_UTP_2026.pptx` — Presentación en PowerPoint.
- `Guion_Lectura_Exposicion.pdf` y `Guion_Lectura_Exposicion.md` — Guion de apoyo.

## Cómo ejecutarlo localmente (sin instalar paquetes)

Requiere Python 3.10 o superior:

### 1. En consola (compatible con Narrador de Windows)
```bash
python app_web/consola_estadistica.py
```
O en Windows con doble clic en `app_web/iniciar_consola.bat`. Para activar lectura automática por voz en Windows desde el arranque:
```bash
python app_web/consola_estadistica.py --voz
```

### 2. Aplicación web local
```bash
python app_web/servidor.py
```
O en Windows con doble clic en `app_web/iniciar_app.bat` (abre `http://127.0.0.1:8050`).
