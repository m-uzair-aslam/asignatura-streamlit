import streamlit as st

from config import ASIGNATURA
from utils import cabecera_universitaria, escanear, obtener_progreso

df = escanear()
completados = obtener_progreso()

cabecera_universitaria(
    kicker=f'{ASIGNATURA["universidad"]} · {ASIGNATURA["curso"]}',
    titulo=ASIGNATURA["titulo"],
    subtitulo=ASIGNATURA["descripcion"],
    meta=f'Arquitectura Tecnològica del Projecte: {ASIGNATURA["arquitectura"]}',
)

total_docs = len(df)
hechos = sum(1 for r in df.ruta if r in completados)
pct_progreso = (hechos / total_docs * 100) if total_docs > 0 else 0
total_paginas = int(df.paginas.sum()) if not df.empty else 0
tiempo_total_min = int(df.minutos.sum()) if not df.empty else 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Documentos Totales", total_docs, f"{int((df.clave == 'apuntes').sum())} apuntes teóricos")
c2.metric("Colecciones de Problemas", int((df.clave == "ejercicios").sum()), "Enunciados y soluciones")
c3.metric("Páginas Indexadas", total_paginas, f"Lectura: ~{tiempo_total_min} min")
c4.metric("Progreso de Estudio", f"{pct_progreso:.0f}%", f"{hechos} de {total_docs} completados")
c5.metric("Volumen Documental", f"{df.kb.sum() / 1024:.1f} MB", "Corpus verificado")

st.divider()

st.subheader("Módulos Docentes y Herramientas del Portal")
a, b, c = st.columns(3)
with a.container(border=True):
    st.markdown('<span class="upc-tag-blue">CONSULTA DOCUMENTAL & WEB</span>', unsafe_allow_html=True)
    st.markdown("#### Asistente Documental")
    st.write(
        "Resuelve dudas consultando directamente los PDFs subidos (citando fichero y página). "
        "Si un concepto no figura en los apuntes, realiza una búsqueda externa en Internet advirtiendo de ello."
    )
    st.page_link("vistas/chatbot.py", label="Abrir Asistente Documental", icon=":material/chat:")

with b.container(border=True):
    st.markdown('<span class="upc-tag-blue">EVALUACIÓN FORMATIVA</span>', unsafe_allow_html=True)
    st.markdown("#### Autoevaluación Oficial")
    st.write(
        "Cuestionario técnico extraído directamente de los apuntes y ejercicios de Streamlit, "
        "FastAPI (Pydantic, Async, JWT, CORS, UploadFile) y conexión con Unity."
    )
    st.page_link("vistas/quiz.py", label="Iniciar Autoevaluación", icon=":material/fact_check:")

with c.container(border=True):
    st.markdown('<span class="upc-tag-blue">SIMULACIÓN PRÁCTICA</span>', unsafe_allow_html=True)
    st.markdown("#### Simulador de Arquitectura")
    st.write(
        "Prueba en tiempo real las peticiones HTTP entre Unity y FastAPI (/robot/decisio), "
        "el rendimiento asíncrono con caché SHA-256 y el validador de modelos Pydantic."
    )
    st.page_link("vistas/laboratorio.py", label="Abrir Simulador Interactivo", icon=":material/science:")

d, e, f = st.columns(3)
with d.container(border=True):
    st.markdown('<span class="upc-tag">TEORÍA</span>', unsafe_allow_html=True)
    st.markdown("#### Apuntes de la Asignatura")
    st.write(
        "Documentación técnica de Streamlit, Desarrollo Backend con FastAPI, Integración "
        "Streamlit-FastAPI y Conexión entre Unity y FastAPI."
    )
    st.page_link("vistas/apuntes.py", label="Consultar Apuntes", icon=":material/menu_book:")

with e.container(border=True):
    st.markdown('<span class="upc-tag">PRÁCTICA</span>', unsafe_allow_html=True)
    st.markdown("#### Problemas y Soluciones")
    st.write(
        "Colecciones oficiales de ejercicios y soluciones detalladas sobre ciclo de ejecución, "
        "memoria caché, sesiones, endpoints asíncronos y seguridad."
    )
    st.page_link("vistas/ejercicios.py", label="Consultar Ejercicios", icon=":material/assignment:")

with f.container(border=True):
    st.markdown('<span class="upc-tag">REFERENCIA RÁPIDA</span>', unsafe_allow_html=True)
    st.markdown("#### Guía Rápida de Código")
    st.write(
        "Síntesis de fragmentos de código C# y Python listos para revisar: UnityWebRequest, "
        "Corutinas, Pydantic, Depends, UploadFile y Callbacks."
    )
    st.page_link("vistas/fichas.py", label="Abrir Guía de Código", icon=":material/terminal:")
