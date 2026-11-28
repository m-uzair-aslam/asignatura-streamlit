import streamlit as st

from config import ASIGNATURA
from utils import SECCIONES, escanear, obtener_progreso

st.markdown(
    """
    <div class="raia-hero" style="padding: 1.5rem 2rem;">
        <span class="raia-badge">ARQUITECTURA DE CONTENIDOS</span>
        <span class="raia-badge">GRAFO DINÁMICO</span>
        <h1>🕸️ Mapa Interactivo de la Asignatura</h1>
        <p style="margin-bottom:0;">
            Visualización en tiempo real de la estructura de carpetas, temas, apuntes y ejercicios.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

df = escanear()
if df.empty:
    st.info("Todavía no hay documentos en `apuntes/` o `ejercicios/`. El grafo se generará automáticamente al añadir archivos.")
    st.stop()

completados = obtener_progreso()
limpio = lambda s: str(s).replace('"', "'")

dot = [
    "digraph G {",
    "rankdir=LR;",
    'bgcolor="transparent";',
    'node [shape=box, style="rounded,filled", fontname="Helvetica", color="#4F46E5", penwidth=1.4];',
    'edge [color="#94A3B8", penwidth=1.2];',
    f'raiz [label="{limpio(ASIGNATURA["corto"])}\\n{len(df)} docs", fillcolor="#4F46E5", fontcolor="white"];',
]

for clave, (etiqueta, _) in SECCIONES.items():
    sub = df[df.clave == clave]
    if sub.empty:
        continue
    dot.append(f's_{clave} [label="{etiqueta}\\n{len(sub)} doc. · {int(sub.paginas.sum())} pág.", fillcolor="#C7D2FE", fontcolor="#1E1B4B"];')
    dot.append(f"raiz -> s_{clave};")
    for i, (tema, grupo) in enumerate(sub.groupby("tema", sort=False)):
        n = len(grupo)
        hechos = sum(1 for r in grupo.ruta if r in completados)
        color_nodo = "#A7F3D0" if hechos == n and n > 0 else "#EEF2FF"
        dot.append(
            f't_{clave}_{i} [label="{limpio(tema)}\\n{hechos}/{n} completados", fillcolor="{color_nodo}", fontcolor="#0F172A"];'
        )
        dot.append(f"s_{clave} -> t_{clave}_{i};")
dot.append("}")

st.graphviz_chart("\n".join(dot))

st.subheader("📊 Matriz de Documentos y Páginas por Tema")
c1, c2 = st.columns(2)
with c1:
    st.caption("Nº de documentos por tema y sección")
    st.dataframe(
        df.pivot_table(index="tema", columns="seccion", values="fichero", aggfunc="count", fill_value=0),
        use_container_width=True,
    )
with c2:
    st.caption("Nº de páginas totales por tema y sección")
    st.dataframe(
        df.pivot_table(index="tema", columns="seccion", values="paginas", aggfunc="sum", fill_value=0),
        use_container_width=True,
    )
