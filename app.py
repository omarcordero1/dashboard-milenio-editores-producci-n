"""
Centro de Inteligencia Editorial — Milenio 2026
Dashboard de productividad, especialización y sinergias de editores.

Ejecutar con:  streamlit run app.py
Requiere: dashboard_data.json (generado por Milenio.ipynb) y milenio_monograma.jpg en la misma carpeta.
"""

import json
import base64
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

# ----------------------------------------------------------------------------
# Configuración de página + identidad de marca
# ----------------------------------------------------------------------------
MILENIO_ROJO = "#D51417"
MILENIO_ROJO_OSCURO = "#A10F12"
GRIS_TEXTO = "#1A1A1A"
GRIS_CLARO = "#F5F5F5"

st.set_page_config(
    page_title="Milenio | Centro de Inteligencia Editorial",
    page_icon="🅜",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_DIR = Path(__file__).parent


def _logo_base64():
    logo_path = APP_DIR / "milenio_monograma.jpg"
    if logo_path.exists():
        return base64.b64encode(logo_path.read_bytes()).decode()
    return None


LOGO_B64 = _logo_base64()

st.markdown(
    f"""
    <style>
    .stApp {{ background-color: #FFFFFF; }}
    #MainMenu, footer {{ visibility: hidden; }}

    .milenio-header {{
        display: flex;
        align-items: center;
        gap: 16px;
        background: linear-gradient(90deg, {MILENIO_ROJO} 0%, {MILENIO_ROJO_OSCURO} 100%);
        padding: 18px 28px;
        border-radius: 10px;
        margin-bottom: 22px;
    }}
    .milenio-header img {{
        width: 52px; height: 52px; border-radius: 50%;
    }}
    .milenio-header h1 {{
        color: white; font-size: 26px; font-weight: 800; margin: 0; letter-spacing: -0.5px;
    }}
    .milenio-header p {{
        color: #FFE5E5; font-size: 13px; margin: 2px 0 0 0; font-weight: 400;
    }}

    div[data-testid="stMetric"] {{
        background-color: {GRIS_CLARO};
        border-left: 5px solid {MILENIO_ROJO};
        border-radius: 8px;
        padding: 14px 16px;
    }}
    div[data-testid="stMetricLabel"] {{ color: #555555; }}
    div[data-testid="stMetricValue"] {{ color: {GRIS_TEXTO}; font-weight: 700; }}

    .stTabs [data-baseweb="tab-list"] {{ gap: 4px; }}
    .stTabs [data-baseweb="tab"] {{
        background-color: {GRIS_CLARO};
        border-radius: 6px 6px 0 0;
        padding: 8px 18px;
        font-weight: 600;
        color: {GRIS_TEXTO};
    }}
    .stTabs [aria-selected="true"] {{
        background-color: {MILENIO_ROJO} !important;
        color: white !important;
    }}

    .seccion-titulo {{
        color: {MILENIO_ROJO_OSCURO};
        font-weight: 700;
        font-size: 18px;
        margin-top: 6px;
        border-bottom: 2px solid {MILENIO_ROJO};
        padding-bottom: 4px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

logo_tag = f'<img src="data:image/jpeg;base64,{LOGO_B64}" />' if LOGO_B64 else ""
st.markdown(
    f"""
    <div class="milenio-header">
        {logo_tag}
        <div>
            <h1>Centro de Inteligencia Editorial</h1>
            <p>Productividad, especialización y sinergias del equipo editorial · Milenio 2026</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Carga de datos agregados (generados por Milenio.ipynb)
# ----------------------------------------------------------------------------
@st.cache_data
def cargar_datos():
    with open(APP_DIR / "dashboard_data.json", encoding="utf-8") as f:
        return json.load(f)


try:
    data = cargar_datos()
except FileNotFoundError:
    st.error(
        "No se encontró `dashboard_data.json`. Corre primero `Milenio.ipynb` completo "
        "(o el pipeline en Snowflake que lo alimenta) para generar los datos agregados."
    )
    st.stop()

resumen_general = data["resumen_general"]
dias_orden = data["dias_orden"]
resumen_editores = pd.DataFrame(data["resumen_editores"])
PLOTLY_ESCALA_ROJA = [
    [0.0, "#FFF5F5"], [0.25, "#FFC9C9"], [0.5, "#F08080"], [0.75, "#D51417"], [1.0, "#7A0C0E"],
]

# ----------------------------------------------------------------------------
# Sidebar — filtros
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown(f"<div style='color:{MILENIO_ROJO};font-weight:800;font-size:18px;'>Filtros</div>", unsafe_allow_html=True)
    editores_disponibles = sorted(resumen_editores["editor"].unique().tolist())
    editor_sel = st.selectbox(
        "Editor (para vista individual)",
        options=editores_disponibles,
        index=0,
    )
    min_notas = st.slider("Volumen mínimo de notas a considerar", 30, 500, 30, step=10)
    st.caption("Ajusta el umbral para excluir editores con poca actividad de las tablas.")
    st.divider()
    st.caption("Fuente: Milenio_2026.csv · Ene–May 2026 · Generado desde Milenio.ipynb")

resumen_filtrado = resumen_editores[resumen_editores["total_notas"] >= min_notas].reset_index(drop=True)

# ----------------------------------------------------------------------------
# KPIs
# ----------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Notas totales", f"{resumen_general['total_notas']:,}")
c2.metric("Editores activos", resumen_general["editores_activos"])
c3.metric("Secciones cubiertas", resumen_general["secciones_cubiertas"])
c4.metric("Promedio de notas / día", resumen_general["promedio_notas_dia"])

st.write("")

tab_general, tab_editor, tab_sinergias, tab_resumen = st.tabs(
    ["📊 Vista general", "🧑‍💻 Por editor", "🤝 Sinergias", "📋 Resumen ejecutivo"]
)

# ----------------------------------------------------------------------------
# TAB 1 — Vista general
# ----------------------------------------------------------------------------
with tab_general:
    st.markdown('<p class="seccion-titulo">Producción por día y hora (toda la redacción)</p>', unsafe_allow_html=True)
    heat = data["heatmap_global"]
    fig = go.Figure(
        data=go.Heatmap(
            z=heat["valores"],
            x=heat["horas"],
            y=heat["dias"],
            colorscale=PLOTLY_ESCALA_ROJA,
            hovertemplate="Día: %{y}<br>Hora: %{x}h<br>Notas: %{z}<extra></extra>",
        )
    )
    fig.update_layout(
        height=380, margin=dict(l=10, r=10, t=10, b=10),
        xaxis_title="Hora del día", yaxis_title="",
        yaxis=dict(categoryorder="array", categoryarray=list(reversed(dias_orden))),
    )
    st.plotly_chart(fig, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<p class="seccion-titulo">Volumen por mes</p>', unsafe_allow_html=True)
        vol_mes = pd.Series(data["volumen_por_mes"]).sort_index()
        fig2 = px.bar(x=vol_mes.index, y=vol_mes.values, color_discrete_sequence=[MILENIO_ROJO])
        fig2.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10), xaxis_title="", yaxis_title="Notas")
        st.plotly_chart(fig2, use_container_width=True)
    with col_b:
        st.markdown('<p class="seccion-titulo">Top secciones del sitio</p>', unsafe_allow_html=True)
        dist_sec = pd.Series(data["distribucion_secciones_global"]).sort_values(ascending=False).head(12)
        fig3 = px.bar(
            x=dist_sec.values, y=dist_sec.index, orientation="h",
            color_discrete_sequence=[MILENIO_ROJO_OSCURO],
        )
        fig3.update_layout(
            height=320, margin=dict(l=10, r=10, t=10, b=10),
            xaxis_title="% de notas", yaxis_title="",
            yaxis=dict(categoryorder="total ascending"),
        )
        st.plotly_chart(fig3, use_container_width=True)

# ----------------------------------------------------------------------------
# TAB 2 — Por editor
# ----------------------------------------------------------------------------
with tab_editor:
    fila_editor = resumen_editores[resumen_editores["editor"] == editor_sel]
    if fila_editor.empty:
        st.warning("Este editor no tiene suficiente volumen para el análisis detallado.")
    else:
        fila_editor = fila_editor.iloc[0]
        st.markdown(f"### {editor_sel}")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total de notas", int(fila_editor["total_notas"]))
        m2.metric("Día más frecuente", fila_editor["dia_mas_frecuente"] or "—")
        m3.metric("Hora más frecuente", f"{fila_editor['hora_mas_frecuente']}h" if pd.notna(fila_editor["hora_mas_frecuente"]) else "—")
        m4.metric("Sección estrella", fila_editor["seccion_estrella"] or "—")

        col_a, col_b = st.columns([1.3, 1])
        with col_a:
            st.markdown('<p class="seccion-titulo">Su franja horaria de trabajo</p>', unsafe_allow_html=True)
            if editor_sel in data["heatmaps_por_editor"]:
                valores = data["heatmaps_por_editor"][editor_sel]
                fig4 = go.Figure(
                    data=go.Heatmap(
                        z=valores, x=list(range(24)), y=dias_orden,
                        colorscale=PLOTLY_ESCALA_ROJA,
                        hovertemplate="Día: %{y}<br>Hora: %{x}h<br>Notas: %{z}<extra></extra>",
                    )
                )
                fig4.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Hora del día")
                st.plotly_chart(fig4, use_container_width=True)
            else:
                st.info("Este editor está fuera del top 20 por volumen; no se generó su heatmap individual en el notebook. Puedes ampliar `top_editores` en `Milenio.ipynb` y re-exportar.")

        with col_b:
            st.markdown('<p class="seccion-titulo">Secciones donde destaca (lift)</p>', unsafe_allow_html=True)
            espec = data["especializacion_por_editor"].get(editor_sel)
            if espec:
                espec_df = pd.DataFrame(espec)
                fig5 = px.bar(
                    espec_df, x="lift", y="seccion", orientation="h",
                    color_discrete_sequence=[MILENIO_ROJO],
                    hover_data=["notas", "participacion_pct"],
                )
                fig5.update_layout(
                    height=340, margin=dict(l=10, r=10, t=10, b=10),
                    xaxis_title="Lift vs. promedio del sitio", yaxis_title="",
                    yaxis=dict(categoryorder="total ascending"),
                )
                fig5.add_vline(x=1, line_dash="dash", line_color="gray")
                st.plotly_chart(fig5, use_container_width=True)
            else:
                st.info("Sin datos suficientes de especialización para este editor.")

        col_c, col_d = st.columns(2)
        with col_c:
            st.markdown('<p class="seccion-titulo">Temas frecuentes en sus títulos</p>', unsafe_allow_html=True)
            temas = data["temas_por_editor"].get(editor_sel, [])
            if temas:
                for t in temas:
                    st.markdown(
                        f"<span style='background:{GRIS_CLARO};border-radius:14px;padding:5px 12px;"
                        f"margin:3px;display:inline-block;font-size:13px;color:{GRIS_TEXTO};'>{t}</span>",
                        unsafe_allow_html=True,
                    )
            else:
                st.caption("Sin temas distintivos detectados.")
        with col_d:
            st.markdown('<p class="seccion-titulo">Principales autores/fuentes</p>', unsafe_allow_html=True)
            autores = data["colaboracion_editor_autor"].get(editor_sel, {})
            if autores:
                autores_df = pd.DataFrame({"autor": list(autores.keys()), "pct": list(autores.values())})
                fig6 = px.pie(autores_df, names="autor", values="pct", hole=0.55,
                              color_discrete_sequence=px.colors.sequential.Reds[::-1])
                fig6.update_layout(height=300, margin=dict(l=10, r=10, t=10, b=10), showlegend=True)
                st.plotly_chart(fig6, use_container_width=True)

# ----------------------------------------------------------------------------
# TAB 3 — Sinergias
# ----------------------------------------------------------------------------
with tab_sinergias:
    st.markdown('<p class="seccion-titulo">Pares "espejo" — respaldo mutuo (secciones muy similares)</p>', unsafe_allow_html=True)
    st.caption("Buenos candidatos para cubrirse en vacaciones, guardias o picos de noticia: ya conocen el mismo terreno.")
    espejo_df = pd.DataFrame(data["pares_espejo"])
    if not espejo_df.empty:
        espejo_df["similitud"] = (espejo_df["similitud"] * 100).round(1)
        st.dataframe(
            espejo_df.rename(columns={
                "editor_1": "Editor A", "editor_2": "Editor B",
                "similitud": "Similitud (%)", "volumen_conjunto": "Notas combinadas",
            }),
            use_container_width=True, hide_index=True,
        )

    st.markdown('<p class="seccion-titulo">Pares complementarios — coberturas conjuntas (secciones distintas)</p>', unsafe_allow_html=True)
    st.caption("Buenos candidatos para especiales multi-sección: cubren terreno distinto y suman alcance.")
    comp_df = pd.DataFrame(data["pares_complementarios"])
    if not comp_df.empty:
        comp_df["similitud"] = (comp_df["similitud"] * 100).round(1)
        st.dataframe(
            comp_df.rename(columns={
                "editor_1": "Editor A", "editor_2": "Editor B",
                "similitud": "Similitud (%)", "volumen_conjunto": "Notas combinadas",
            }),
            use_container_width=True, hide_index=True,
        )

    st.markdown('<p class="seccion-titulo">Dependencia de fuente por editor</p>', unsafe_allow_html=True)
    st.caption("Editores cuyo autor/agencia #1 concentra un % muy alto de sus notas — riesgo si esa fuente falla.")
    dep_df = resumen_filtrado[["editor", "dependencia_autor_pct", "total_notas"]].sort_values(
        "dependencia_autor_pct", ascending=False
    ).head(15)
    fig7 = px.bar(
        dep_df, x="dependencia_autor_pct", y="editor", orientation="h",
        color_discrete_sequence=[MILENIO_ROJO_OSCURO],
    )
    fig7.update_layout(
        height=420, margin=dict(l=10, r=10, t=10, b=10),
        xaxis_title="% de notas del autor principal", yaxis_title="",
        yaxis=dict(categoryorder="total ascending"),
    )
    st.plotly_chart(fig7, use_container_width=True)

# ----------------------------------------------------------------------------
# TAB 4 — Resumen ejecutivo
# ----------------------------------------------------------------------------
with tab_resumen:
    st.markdown('<p class="seccion-titulo">Tabla consolidada por editor</p>', unsafe_allow_html=True)
    st.dataframe(
        resumen_filtrado.rename(columns={
            "editor": "Editor", "total_notas": "Notas totales",
            "dia_mas_frecuente": "Día frecuente", "hora_mas_frecuente": "Hora frecuente",
            "seccion_estrella": "Sección estrella", "lift_seccion_estrella": "Lift",
            "temas_frecuentes": "Temas frecuentes", "dependencia_autor_pct": "Dependencia autor (%)",
        }),
        use_container_width=True, hide_index=True, height=520,
    )
    st.download_button(
        "⬇️ Descargar resumen (CSV)",
        data=resumen_filtrado.to_csv(index=False).encode("utf-8"),
        file_name="resumen_editores_milenio.csv",
        mime="text/csv",
    )
