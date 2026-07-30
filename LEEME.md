# Milenio 2026 — Inteligencia Editorial de Editores

## Archivos
- **`Milenio.ipynb`** — notebook de análisis completo (productividad por día/hora, especialización por sección con índice de lift, temas por TF-IDF, sinergias entre editores, dependencia de fuentes). Ya viene ejecutado con resultados.
- **`dashboard_data.json`** — datos agregados que genera el notebook (celda 9) y que consume el dashboard. Si vuelves a correr el notebook con datos nuevos, este archivo se sobreescribe automáticamente.
- **`resumen_editores.csv`** — la tabla ejecutiva en CSV, para compartir con jefes de edición sin abrir el dashboard.
- **`app.py`** — dashboard interactivo en Streamlit con la identidad visual de Milenio.
- **`milenio_monograma.jpg`** — logo usado en el header del dashboard.
- **`.streamlit/config.toml`** — tema con los colores de marca (rojo Milenio `#D51417`).

## Cómo correr el dashboard

```bash
pip install -r requirements.txt
streamlit run app.py
```

Se abre en `http://localhost:8501`.

## Sobre Snowflake

Este entorno no tiene credenciales de Snowflake, así que el análisis corrió directamente sobre `Milenio_2026.csv`. En la celda 1 del notebook (sección "Carga de datos") dejé la plantilla comentada con `snowflake-connector-python` para que, una vez subida la tabla a Snowflake, solo se descomente y se pongan las credenciales — el resto del notebook (limpieza, análisis, export) no cambia, porque todo trabaja sobre el DataFrame `df`.

## Cómo se define "sinergia" entre editores

- **Pares espejo** (alta similitud de coseno en su distribución de secciones): buenos para respaldo mutuo (guardias, vacaciones, picos de noticia).
- **Pares complementarios** (baja similitud + alto volumen conjunto): buenos para coberturas especiales multi-sección.
- **Dependencia de autor**: % de notas de un editor que vienen de una sola fuente/agencia — señala riesgo de concentración, no una sinergia en sí, pero es clave para planear.

## Umbral de volumen mínimo

Editores con menos de 30 notas en el periodo (ene–may 2026) se excluyen de las tablas de especialización y sinergias para que el ruido estadístico no distorsione las conclusiones. Esto se puede ajustar con el slider del dashboard o la constante `MIN_NOTAS` en el notebook.
