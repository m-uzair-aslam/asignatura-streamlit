import streamlit as st

from config import ASIGNATURA
from utils import SECCIONES, cabecera_universitaria, escanear, obtener_progreso

cabecera_universitaria(
    kicker="ARQUITECTURA DEL PROJECTE I ESTRUCTURA DOCUMENTAL",
    titulo="Arquitectura del Sistema y Mapa de Contenidos",
    subtitulo=(
        "Diagrama de la arquitectura cliente-servidor desacoplada del proyecto (Unity, FastAPI y Streamlit) "
        "y estructura jerárquica de los documentos disponibles en el repositorio."
    ),
)

st.subheader("1. Arquitectura Cliente-Servidor Desacoplada del Proyecto")
st.caption("Esquema técnico basado en: Desenvolupament Backend amb FastAPI.pdf (pág. 1) y Connexio entre Unity i FastAPI.pdf")

dot_arq = """
digraph Arquitectura {
    rankdir=LR;
    bgcolor="transparent";
    node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11, color="#005A9C", penwidth=1.4];
    edge [fontname="Helvetica", fontsize=10, color="#475569", penwidth=1.2];

    unity [label="1. Entorn Immersiu 3D\\nUnity (C#)\\nUnityWebRequest / Corutines", fillcolor="#E0F2FE", fontcolor="#0F172A"];
    streamlit [label="3. Panell Web de Suport\\nStreamlit (Python)\\nsession_state / cache_data", fillcolor="#E0F2FE", fontcolor="#0F172A"];
    fastapi [label="2. Servidor Central (Backend)\\nFastAPI + Uvicorn (ASGI)\\nPydantic / OAuth2 JWT / CORS", fillcolor="#005A9C", fontcolor="white"];
    ia [label="Mòdul d'IA i Visió\\nPyTorch / YOLO / Pillow\\n@lru_cache (SHA-256)", fillcolor="#F1F5F9", fontcolor="#0F172A"];
    db [label="Persistència de Dades\\nobres.xlsx (Pandas / OpenPyXL)\\no PostgreSQL / MongoDB", fillcolor="#F1F5F9", fontcolor="#0F172A"];

    unity -> fastapi [label="HTTP GET / POST\\nJSON / multipart"];
    fastapi -> unity [label="JSONResponse\\n200 OK / 422 / 401"];
    streamlit -> fastapi [label="requests.get / post"];
    fastapi -> ia [label="Bytes imatge en RAM\\n(UploadFile)"];
    fastapi -> db [label="CRUD / Lectura i Escriptura"];
}
"""
st.graphviz_chart(dot_arq)

st.divider()
st.subheader("2. Grafo de Documentos del Repositorio Docente")

df = escanear()
if df.empty:
    st.info("Todavía no hay documentos en el repositorio.")
    st.stop()

completados = obtener_progreso()
limpio = lambda s: str(s).replace('"', "'")

dot = [
    "digraph G {",
    "rankdir=LR;",
    'bgcolor="transparent";',
    'node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=10, color="#005A9C", penwidth=1.3];',
    'edge [color="#94A3B8", penwidth=1.1];',
    f'raiz [label="{limpio(ASIGNATURA["corto"])}\\n{len(df)} documentos · {int(df.paginas.sum())} pág.", fillcolor="#005A9C", fontcolor="white"];',
]

for clave, (etiqueta, _) in SECCIONES.items():
    sub = df[df.clave == clave]
    if sub.empty:
        continue
    dot.append(
        f's_{clave} [label="{etiqueta}\\n{len(sub)} doc. · {int(sub.paginas.sum())} pág.", fillcolor="#E0F2FE", fontcolor="#0F172A"];'
    )
    dot.append(f"raiz -> s_{clave};")
    for i, r in enumerate(sub.itertuples()):
        hecho = r.ruta in completados
        color_nodo = "#DCFCE7" if hecho else "#FFFFFF"
        estado = "Completado" if hecho else f"{r.paginas} pág."
        dot.append(
            f'd_{clave}_{i} [label="{limpio(r.titulo)}\\n({estado})", fillcolor="{color_nodo}", fontcolor="#0F172A"];'
        )
        dot.append(f"s_{clave} -> d_{clave}_{i};")
dot.append("}")

st.graphviz_chart("\n".join(dot))
