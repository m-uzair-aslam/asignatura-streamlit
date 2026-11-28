import streamlit as st

from config import ASIGNATURA
from utils import BASE, escanear, obtener_progreso, top_conceptos_clave

df = escanear()
completados = obtener_progreso()

portada = BASE / "assets" / "portada.png"
if portada.exists():
    st.image(str(portada))

badges_html = "".join([f'<span class="raia-badge">{t}</span>' for t in ASIGNATURA.get("tags", [])])
st.markdown(
    f"""
    <div class="raia-hero">
        {badges_html}
        <h1>🥽 {ASIGNATURA["titulo"]}</h1>
        <p>{ASIGNATURA["descripcion"]}</p>
        <div style="font-size:0.88rem; opacity:0.85;">
            📍 {ASIGNATURA["curso"]} &nbsp;·&nbsp; 🧠 {ASIGNATURA["profesor"]}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Métricas principales de un vistazo
total_docs = len(df)
hechos = sum(1 for r in df.ruta if r in completados)
pct_progreso = (hechos / total_docs * 100) if total_docs > 0 else 0
total_paginas = int(df.paginas.sum()) if not df.empty else 0
tiempo_total_min = int(df.minutos.sum()) if not df.empty else 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("📚 Documentos", total_docs, f"{int((df.clave == 'apuntes').sum())} apuntes")
c2.metric("📝 Ejercicios", int((df.clave == "ejercicios").sum()), f"{df.tema.nunique() if not df.empty else 0} temas")
c3.metric("📄 Páginas totales", total_paginas, f"~{tiempo_total_min} min lectura")
c4.metric("✅ Tu progreso", f"{pct_progreso:.0f}%", f"{hechos} de {total_docs} leídos")
c5.metric("💾 Peso del corpus", f"{df.kb.sum() / 1024:.1f} MB", "Indexado para IA")

st.divider()

st.subheader("🚀 Centro de Herramientas Interactivas AR & IA")
a, b, c = st.columns(3)
with a.container(border=True):
    st.markdown("#### 🤖 Xatbot IA (RAG)")
    st.write("Haz preguntas sobre apuntes, ejercicios o teoría de AR/IA y recibe respuestas al instante.")
    st.page_link("vistas/chatbot.py", label="Abrir Xatbot IA", icon=":material/smart_toy:")

with b.container(border=True):
    st.markdown("#### 🎯 Quiz de Autoevaluación")
    st.write("Practica con preguntas interactivas sobre SLAM, Tracking 3D, Calibración, IA y tus PDFs.")
    st.page_link("vistas/quiz.py", label="Empezar Quiz", icon=":material/quiz:")

with c.container(border=True):
    st.markdown("#### 📊 Analítica & Estadísticas")
    st.write("Explora tiempos de lectura, ranking de conceptos clave, páginas por tema y tu progreso.")
    st.page_link("vistas/estadisticas.py", label="Ver Estadísticas", icon=":material/monitoring:")

d, e, f = st.columns(3)
with d.container(border=True):
    st.markdown("#### 📖 Apuntes de Teoría")
    st.write("Consulta los temas de la asignatura con visor PDF integrado, tiempo de lectura y progreso.")
    st.page_link("vistas/apuntes.py", label="Ir a Apuntes", icon=":material/menu_book:")

with e.container(border=True):
    st.markdown("#### 🧪 Ejercicios Prácticos")
    st.write("Enunciados, problemas y prácticas de laboratorio organizados por bloques temáticos.")
    st.page_link("vistas/ejercicios.py", label="Ir a Ejercicios", icon=":material/edit_note:")

with f.container(border=True):
    st.markdown("#### 🔎 Buscador & Mapa")
    st.write("Localiza cualquier palabra dentro de todos los PDFs o explora el grafo de la asignatura.")
    st.page_link("vistas/buscar.py", label="Buscar en PDFs", icon=":material/search:")

# Conceptos clave detectados automáticamente en los PDFs (o etiquetas de AR/IA si aún no hay PDFs)
conceptos = top_conceptos_clave(16)
st.divider()
st.subheader("🧬 Ecosistema de Conceptos Clave")
if conceptos:
    st.caption("Términos más relevantes extraídos automáticamente del interior de tus documentos PDF:")
    chips_html = "".join([f'<span class="raia-chip">{palabra.capitalize()} ({freq})</span>' for palabra, freq in conceptos])
    st.markdown(chips_html, unsafe_allow_html=True)
else:
    st.caption("Áreas tecnológicas principales de Realitat Augmentada amb Intel·ligència Artificial:")
    temas_raia = [
        "Visión por Computador", "SLAM Visual-Inercial", "Tracking 6DoF", "Calibración de Cámara",
        "Homografías & Registro 3D", "Marcadores Fiduciales (ArUco)", "Redes Neuronales Convolucionales (CNN)",
        "Estimación de Profundidad Monocular", "Segmentación Semántica & Oclusión AR",
        "NeRF & 3D Gaussian Splatting", "Spatial Computing", "Detección de Objetos en Tiempo Real (YOLO)",
    ]
    chips_html = "".join([f'<span class="raia-chip">✨ {t}</span>' for t in temas_raia])
    st.markdown(chips_html, unsafe_allow_html=True)
