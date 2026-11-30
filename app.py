import hmac
import time

import streamlit as st

from config import ASIGNATURA
from utils import cabecera_universitaria, escanear, inyectar_css, obtener_progreso

st.set_page_config(
    page_title=f'{ASIGNATURA["corto"]} · UPC',
    page_icon=":material/school:",
    layout="wide",
)
inyectar_css()


def clave_real():
    try:
        return str(st.secrets["PASSWORD"])
    except Exception:
        return None


def puerta():
    if st.session_state.get("autenticado"):
        return
    real = clave_real()
    _, centro, _ = st.columns([1, 2, 1])
    with centro:
        cabecera_universitaria(
            kicker=ASIGNATURA["universidad"],
            titulo=ASIGNATURA["titulo"],
            subtitulo="Portal docent d'accés restringit als estudiants matriculats a l'assignatura.",
            meta=f'{ASIGNATURA["curso"]} · {ASIGNATURA["arquitectura"]}',
        )
        if real is None:
            st.error("La contrasenya no està configurada (falta PASSWORD a Secrets).")
            st.stop()
        intentos = st.session_state.get("intentos", 0)
        if intentos >= 5:
            st.error("Massa intents fallits. Recarrega la pàgina.")
            st.stop()
        with st.form("login"):
            clave = st.text_input("Clau d'accés", type="password")
            enviar = st.form_submit_button("Accedir al Portal Docent", use_container_width=True, type="primary")
        if enviar:
            if hmac.compare_digest(clave.encode(), real.encode()):
                st.session_state["autenticado"] = True
                st.rerun()
            st.session_state["intentos"] = intentos + 1
            time.sleep(1)
            st.error("Clau d'accés incorrecta.")
    st.stop()


puerta()

paginas = {
    "": [
        st.Page("vistas/inicio.py", title="Inicio", icon=":material/home:", default=True),
    ],
    "Docencia": [
        st.Page("vistas/apuntes.py", title="Apuntes", icon=":material/menu_book:"),
        st.Page("vistas/ejercicios.py", title="Ejercicios", icon=":material/assignment:"),
        st.Page("vistas/fichas.py", title="Guía Rápida", icon=":material/terminal:"),
    ],
    "Herramientas": [
        st.Page("vistas/chatbot.py", title="Asistente Documental", icon=":material/chat:"),
        st.Page("vistas/quiz.py", title="Autoevaluación", icon=":material/fact_check:"),
        st.Page("vistas/laboratorio.py", title="Simulador Arquitectura", icon=":material/science:"),
    ],
    "Análisis": [
        st.Page("vistas/buscar.py", title="Buscador PDF", icon=":material/search:"),
        st.Page("vistas/mapa.py", title="Arquitectura y Mapa", icon=":material/account_tree:"),
        st.Page("vistas/estadisticas.py", title="Métricas", icon=":material/bar_chart:"),
    ],
}
pagina = st.navigation(paginas, position="top")

df_nav = escanear()
completados = obtener_progreso()
total_docs = len(df_nav)
hechos = sum(1 for r in df_nav.ruta if r in completados)
pct = (hechos / total_docs) if total_docs > 0 else 0.0

with st.sidebar:
    st.markdown(f"**{ASIGNATURA['universidad']}**")
    st.caption(f"{ASIGNATURA['titulo']} ({ASIGNATURA['corto']})")
    st.divider()
    st.markdown("**Seguimiento de lectura**")
    st.progress(pct, text=f"{hechos} de {total_docs} documentos ({pct*100:.0f}%)")
    if hechos > 0:
        if st.button("Reiniciar seguimiento", use_container_width=True):
            st.session_state["completados"] = set()
            st.rerun()
    st.divider()
    st.page_link("vistas/chatbot.py", label="Asistente Documental", icon=":material/chat:")
    st.page_link("vistas/quiz.py", label="Autoevaluación Oficial", icon=":material/fact_check:")
    st.page_link("vistas/laboratorio.py", label="Simulador Unity-FastAPI", icon=":material/science:")
    st.page_link("vistas/fichas.py", label="Guía Rápida de Código", icon=":material/terminal:")
    st.divider()
    if st.button("Cerrar sesión", icon=":material/logout:", use_container_width=True):
        st.session_state.clear()
        st.rerun()

pagina.run()
