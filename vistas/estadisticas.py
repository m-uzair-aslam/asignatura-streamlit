import streamlit as st

from utils import cabecera_universitaria, escanear, obtener_progreso

cabecera_universitaria(
    kicker="MÈTRIQUES DEL REPOSITORI DOCENT",
    titulo="Estadístiques i Analítica del Material",
    subtitulo=(
        "Anàlisi quantitativa del repositori documental de l'assignatura: distribució de pàgines, "
        "volum de paraules, temps estimats de lectura per document i estat d'avanç."
    ),
)

df = escanear()
completados = obtener_progreso()

if df.empty:
    st.info("Encara no hi ha arxius a `apuntes/` ni a `ejercicios/`.")
    st.stop()

df["completado"] = df["ruta"].isin(completados)
hechos = int(df["completado"].sum())
total = len(df)
pct_doc = (hechos / total * 100) if total > 0 else 0.0
paginas_leidas = int(df[df["completado"]]["paginas"].sum())
paginas_totales = int(df["paginas"].sum())
min_restantes = int(df[~df["completado"]]["minutos"].sum())

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Documents Totals", total, f"{int((df.clave == 'apuntes').sum())} apunts / {int((df.clave == 'ejercicios').sum())} exerc.")
c2.metric("Pàgines Totals", paginas_totales, f"{paginas_leidas} pàgines llegides")
c3.metric("Paraules Indexades", f"{int(df.palabras.sum()):,}", "Corpus complet")
c4.metric("Temps Total Lectura", f"{int(df.minutos.sum())} min", f"{min_restantes} min pendents")
c5.metric("Avanç Personal", f"{pct_doc:.0f}%", f"{hechos} de {total} documents")

tab1, tab2, tab3 = st.tabs([
    "Distribució per Document i Secció",
    "Seguiment d'Estudi",
    "Inventari Documental Complet",
])

with tab1:
    izq, der = st.columns(2)
    with izq:
        st.subheader("Nombre de pàgines per document")
        st.bar_chart(df.set_index("titulo")["paginas"], horizontal=True, color="#005A9C")
    with der:
        st.subheader("Temps estimat de lectura (minuts)")
        st.bar_chart(df.set_index("titulo")["minutos"], horizontal=True, color="#0284C7")

with tab2:
    st.subheader("Desglossament de Progrés per Secció")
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
    resumen_sec["Progrés (%)"] = (resumen_sec["Completados"] / resumen_sec["Total"] * 100).round(1)
    st.dataframe(
        resumen_sec,
        hide_index=True,
        use_container_width=True,
        column_config={
            "seccion": "Secció",
            "Total": "Documents",
            "Completados": "Completats",
            "Paginas_Totales": "Pàgines",
            "Palabras_Totales": "Paraules",
            "Minutos_Lectura": "Lectura (min)",
            "Progrés (%)": st.column_config.ProgressColumn(
                "Progrés (%)", min_value=0, max_value=100, format="%.0f%%"
            ),
        },
    )

with tab3:
    st.subheader("Inventari Tècnic de Fitxers")
    st.dataframe(
        df[["completado", "seccion", "titulo", "fichero", "paginas", "palabras", "minutos", "kb"]],
        hide_index=True,
        use_container_width=True,
        column_config={
            "completado": st.column_config.CheckboxColumn("Llegit"),
            "seccion": "Secció",
            "titulo": "Títol",
            "fichero": "Fitxer",
            "paginas": "Pàgines",
            "palabras": "Paraules",
            "minutos": "Lectura (min)",
            "kb": st.column_config.ProgressColumn(
                "Mida (KB)", min_value=0, max_value=float(max(df.kb.max(), 1.0)), format="%.0f KB"
            ),
        },
    )
    st.download_button(
        "Descarregar inventari en CSV",
        df.drop(columns=["clave"]).to_csv(index=False).encode("utf-8"),
        file_name="inventari_raia.csv",
        mime="text/csv",
    )
