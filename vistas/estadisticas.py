import streamlit as st

from utils import cabecera_universitaria, escanear, obtener_progreso

cabecera_universitaria(
    kicker="MÈTRIQUES DEL REPOSITORI DOCENT",
    titulo="Estadísticas y Analítica del Material",
    subtitulo=(
        "Análisis cuantitativo del repositorio documental de la asignatura: distribución de páginas, "
        "volumen de palabras, tiempos estimados de lectura por documento y estado de avance."
    ),
)

df = escanear()
completados = obtener_progreso()

if df.empty:
    st.info("Todavía no hay archivos en `apuntes/` ni `ejercicios/`.")
    st.stop()

df["completado"] = df["ruta"].isin(completados)
hechos = int(df["completado"].sum())
total = len(df)
pct_doc = (hechos / total * 100) if total > 0 else 0.0
paginas_leidas = int(df[df["completado"]]["paginas"].sum())
paginas_totales = int(df["paginas"].sum())
min_restantes = int(df[~df["completado"]]["minutos"].sum())

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Documentos Totales", total, f"{int((df.clave == 'apuntes').sum())} apuntes / {int((df.clave == 'ejercicios').sum())} ejerc.")
c2.metric("Páginas Totales", paginas_totales, f"{paginas_leidas} páginas leídas")
c3.metric("Palabras Indexadas", f"{int(df.palabras.sum()):,}", "Corpus completo")
c4.metric("Tiempo Total Lectura", f"{int(df.minutos.sum())} min", f"{min_restantes} min pendientes")
c5.metric("Avance Personal", f"{pct_doc:.0f}%", f"{hechos} de {total} documentos")

tab1, tab2, tab3 = st.tabs([
    "Distribución por Documento y Sección",
    "Seguimiento de Estudio",
    "Inventario Documental Completo",
])

with tab1:
    izq, der = st.columns(2)
    with izq:
        st.subheader("Número de páginas por documento")
        st.bar_chart(df.set_index("titulo")["paginas"], horizontal=True, color="#005A9C")
    with der:
        st.subheader("Tiempo estimado de lectura (minutos)")
        st.bar_chart(df.set_index("titulo")["minutos"], horizontal=True, color="#0284C7")

with tab2:
    st.subheader("Desglose de Progreso por Sección")
    resumen_sec = (
        df.groupby("seccion")
        .agg(
            Total=("fichero", "count"),
            Completados=("completado", "sum"),
            Paginas_Totales=("paginas", "sum"),
            Palabras_Totales=("palabras", "sum"),
            Minutos_Lectura=("minutos", "sum"),
        )
        .reset_index()
    )
    resumen_sec["Progreso (%)"] = (resumen_sec["Completados"] / resumen_sec["Total"] * 100).round(1)
    st.dataframe(
        resumen_sec,
        hide_index=True,
        use_container_width=True,
        column_config={
            "seccion": "Sección",
            "Total": "Documentos",
            "Completados": "Completados",
            "Paginas_Totales": "Páginas",
            "Palabras_Totales": "Palabras",
            "Minutos_Lectura": "Lectura (min)",
            "Progreso (%)": st.column_config.ProgressColumn(
                "Progreso (%)", min_value=0, max_value=100, format="%.0f%%"
            ),
        },
    )

with tab3:
    st.subheader("Inventario Técnico de Ficheros")
    st.dataframe(
        df[["completado", "seccion", "titulo", "fichero", "paginas", "palabras", "minutos", "kb"]],
        hide_index=True,
        use_container_width=True,
        column_config={
            "completado": st.column_config.CheckboxColumn("Leído"),
            "seccion": "Sección",
            "titulo": "Título",
            "fichero": "Fichero",
            "paginas": "Páginas",
            "palabras": "Palabras",
            "minutos": "Lectura (min)",
            "kb": st.column_config.ProgressColumn(
                "Tamaño (KB)", min_value=0, max_value=float(max(df.kb.max(), 1.0)), format="%.0f KB"
            ),
        },
    )
    st.download_button(
        "Descargar inventario en CSV",
        df.drop(columns=["clave"]).to_csv(index=False).encode("utf-8"),
        file_name="inventario_raia_upc.csv",
        mime="text/csv",
    )
