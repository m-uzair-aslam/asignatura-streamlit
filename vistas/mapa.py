import streamlit as st

from config import ASIGNATURA, TEMARIO
from utils import SECCIONES, escanear

st.title("Mapa de la asignatura")
st.caption("Se genera desde tus carpetas: al añadir material, el mapa se actualiza.")
df = escanear()
if df.empty:
    st.info("Todavía no hay material.")
    st.stop()

limpio = lambda s: str(s).replace('"', "'")
dot = ["digraph G {", "rankdir=LR;", 'bgcolor="transparent";',
       'node [shape=box, style="rounded,filled", fontname="Helvetica", color="#1F4E79"];',
       f'raiz [label="{limpio(ASIGNATURA["corto"])}", fillcolor="#1F4E79", fontcolor="white"];']
for clave, (etiqueta, _) in SECCIONES.items():
    sub = df[df.clave == clave]
    if sub.empty:
        continue
    dot.append(f's_{clave} [label="{etiqueta}\\n{len(sub)} doc.", fillcolor="#BFD4E8"];')
    dot.append(f"raiz -> s_{clave};")
    for i, (tema, n) in enumerate(sub.groupby("tema", sort=False).size().items()):
        dot.append(f't_{clave}_{i} [label="{limpio(tema)}\\n{n} doc.", fillcolor="#EEF3F8"];')
        dot.append(f"s_{clave} -> t_{clave}_{i};")
dot.append("}")
st.graphviz_chart("\n".join(dot))

st.subheader("Documentos por tema y sección")
st.dataframe(df.pivot_table(index="tema", columns="seccion", values="fichero",
                            aggfunc="count", fill_value=0))

st.subheader("Ruta de estudio recomendada")
for i, (tema, desc) in enumerate(TEMARIO, 1):
    st.markdown(f"**{i}. {tema}**: {desc}")