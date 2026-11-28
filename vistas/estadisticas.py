import pandas as pd
import streamlit as st

from utils import escanear, obtener_progreso, top_conceptos_clave

st.markdown(
    """
    <div class="raia-hero" style="padding: 1.5rem 2rem;">
        <span class="raia-badge">LEARNING ANALYTICS</span>
        <span class="raia-badge">ESTADÍSTICAS DEL CORPUS & ESTUDIO</span>
        <h1>📈 Estadísticas y Analítica de Contenidos</h1>
        <p style="margin-bottom:0;">
            Métricas detalladas sobre páginas, palabras, tiempos estimados de lectura, conceptos clave y tu progreso personal.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

df = escanear()
completados = obtener_progreso()

if df.empty:
    st.info(
        "Todavía no hay archivos en `apuntes/` ni `ejercicios/`. "
        "Añade PDFs para ver las estadísticas de páginas, palabras, tiempos de lectura y conceptos clave."
    )
    st.stop()

df["completado"] = df["ruta"].isin(completados)
hechos = int(df["completado"].sum())
total = len(df)
pct_doc = (hechos / total * 100) if total > 0 else 0.0
paginas_leidas = int(df[df["completado"]]["paginas"].sum())
paginas_totales = int(df["paginas"].sum())
min_restantes = int(df[~df["completado"]]["minutos"].sum())

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Documentos totales", total, f"{df.tema.nunique()} temas")
c2.metric("Páginas de contenido", paginas_totales, f"{paginas_leidas} pág. leídas")
c3.metric("Palabras extraídas", f"{int(df.palabras.sum()):,}", "Indexadas en RAG")
c4.metric("Tiempo total lectura", f"{int(df.minutos.sum())} min", f"{min_restantes} min pendientes")
c5.metric("Progreso completado", f"{pct_doc:.0f}%", f"{hechos}/{total} docs")

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Distribución por Temas y Páginas",
    "🧬 Ranking de Conceptos Clave (NLP)",
    "🎯 Mi Progreso de Estudio",
    "🗂️ Inventario Interactivo",
])

with tab1:
    izq, der = st.columns(2)
    with izq:
        st.subheader("Documentos por sección")
        st.bar_chart(df.groupby("seccion").size(), color="#4F46E5")
    with der:
        st.subheader("Tiempo estimado de lectura por tema (minutos)")
        st.bar_chart(df.groupby("tema")["minutos"].sum(), color="#06B6D4")

    st.subheader("Páginas por tema y sección")
    st.bar_chart(
        df.pivot_table(index="tema", columns="seccion", values="paginas", aggfunc="sum", fill_value=0)
    )

with tab2:
    st.subheader("🧠 Top Conceptos Clave detectados en los PDFs")
    st.caption("Análisis automático de frecuencia léxica (excluyendo palabras vacías) sobre todos los documentos:")
    conceptos = top_conceptos_clave(20)
    if conceptos:
        df_conc = pd.DataFrame(conceptos, columns=["Concepto", "Frecuencia"])
        col_g, col_t = st.columns([2.2, 1])
        with col_g:
            st.bar_chart(df_conc.set_index("Concepto"), horizontal=True, color="#4F46E5")
        with col_t:
            st.dataframe(df_conc, hide_index=True, use_container_width=True)
    else:
        st.info("No se ha detectado texto extraíble en los PDFs actuales.")

with tab3:
    st.subheader("🎯 Desglose de tu Progreso por Tema")
    resumen_tema = (
        df.groupby("tema")
        .agg(
            Total=("fichero", "count"),
            Completados=("completado", "sum"),
            Paginas_Totales=("paginas", "sum"),
            Minutos_Lectura=("minutos", "sum"),
        )
        .reset_index()
    )
    resumen_tema["Progreso (%)"] = (resumen_tema["Completados"] / resumen_tema["Total"] * 100).round(1)
    st.dataframe(
        resumen_tema,
        hide_index=True,
        use_container_width=True,
        column_config={
            "tema": "Tema",
            "Total": "Docs Totales",
            "Completados": "Docs Leídos",
            "Paginas_Totales": "Páginas",
            "Minutos_Lectura": "Tiempo (min)",
            "Progreso (%)": st.column_config.ProgressColumn(
                "Progreso (%)", min_value=0, max_value=100, format="%.0f%%"
            ),
        },
    )

with tab4:
    st.subheader("🗂️ Inventario Completo de la Asignatura")
    st.dataframe(
        df[["completado", "seccion", "tema", "titulo", "tipo", "paginas", "palabras", "minutos", "kb"]],
        hide_index=True,
        use_container_width=True,
        column_config={
            "completado": st.column_config.CheckboxColumn("Leído"),
            "seccion": "Sección",
            "tema": "Tema",
            "titulo": "Documento",
            "tipo": "Tipo",
            "paginas": "Páginas",
            "palabras": "Palabras",
            "minutos": "Lectura (min)",
            "kb": st.column_config.ProgressColumn(
                "Tamaño (KB)", min_value=0, max_value=float(max(df.kb.max(), 1.0)), format="%.0f KB"
            ),
        },
    )
    st.download_button(
        "📥 Descargar inventario analítico (CSV)",
        df.drop(columns=["clave"]).to_csv(index=False).encode("utf-8"),
        file_name="inventario_raia.csv",
        mime="text/csv",
    )
