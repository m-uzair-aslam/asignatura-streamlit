import streamlit as st

from utils import escanear

st.title("Estadísticas del material")
df = escanear()
if df.empty:
    st.info("Todavía no hay material.")
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("Documentos", len(df))
c2.metric("Temas", df.tema.nunique())
c3.metric("Tamaño medio", f"{df.kb.mean():.0f} KB")

izq, der = st.columns(2)
with izq:
    st.subheader("Documentos por sección")
    st.bar_chart(df.groupby("seccion").size())
with der:
    st.subheader("Tipos de fichero")
    st.bar_chart(df.groupby("tipo").size())

st.subheader("Documentos por tema")
st.bar_chart(df.pivot_table(index="tema", columns="seccion", values="fichero",
                            aggfunc="count", fill_value=0))

st.subheader("Inventario completo")
st.dataframe(
    df[["seccion", "tema", "titulo", "tipo", "kb"]],
    hide_index=True,
    column_config={
        "seccion": "Sección", "tema": "Tema", "titulo": "Documento", "tipo": "Tipo",
        "kb": st.column_config.ProgressColumn(
            "Tamaño (KB)", min_value=0, max_value=float(df.kb.max()), format="%.0f"),
    },
)
st.download_button("Descargar inventario (CSV)",
                   df.drop(columns=["clave"]).to_csv(index=False).encode("utf-8"),
                   file_name="inventario.csv", mime="text/csv")