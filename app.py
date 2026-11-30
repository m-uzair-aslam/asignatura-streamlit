import hmac
import time

import streamlit as st

from config import ASIGNATURA
from utils import cabecera_universitaria, escanear, inyectar_css, obtener_progreso

st.set_page_config(
    page_title=ASIGNATURA["corto"],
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
    _, centro, _ = st.columns([1, 1.8, 1])
    with centro:
        cabecera_universitaria(
            kicker="",
            titulo=ASIGNATURA["titulo"],
            subtitulo=ASIGNATURA["descripcion"],
        )
        if real is None:
            st.error("La contrasenya no està configurada (falta PASSWORD a Secrets).")
            st.stop()
        intentos = st.session_state.get("intentos", 0)
        if intentos >= 5:
            st.error("Massa intents fallits. Recarrega la pàgina.")
            st.stop()
        with st.form("login"):
            clave = st.text_input("Contrasenya", type="password")
            enviar = st.form_submit_button("Entrar", use_container_width=True, type="primary")
        if enviar:
            if hmac.compare_digest(clave.encode(), real.encode()):
                st.session_state["autenticado"] = True
                st.rerun()
            st.session_state["intentos"] = intentos + 1
            time.sleep(1)
            st.error("Contrasenya incorrecta.")
    st.stop()


puerta()

paginas = {
    "": [
        st.Page("vistas/inicio.py", title="Inici", icon=":material/home:", default=True),
    ],
    "Material Docent": [
        st.Page("vistas/apuntes.py", title="Apunts", icon=":material/menu_book:"),
        st.Page("vistas/ejercicios.py", title="Exercicis", icon=":material/assignment:"),
        st.Page("vistas/fichas.py", title="Guia de Codi", icon=":material/terminal:"),
    ],
    "Aprenentatge Interactiu": [
        st.Page("vistas/chatbot.py", title="Assistent IA", icon=":material/chat:"),
        st.Page("vistas/quiz.py", title="Autoavaluació", icon=":material/fact_check:"),
        st.Page("vistas/laboratorio.py", title="Simulador", icon=":material/science:"),
    ],
    "Exploració": [
        st.Page("vistas/buscar.py", title="Cercador PDF", icon=":material/search:"),
        st.Page("vistas/mapa.py", title="Arquitectura", icon=":material/account_tree:"),
        st.Page("vistas/estadisticas.py", title="Estadístiques", icon=":material/bar_chart:"),
    ],
}
pagina = st.navigation(paginas, position="top")

df_nav = escanear()
completados = obtener_progreso()
total_docs = len(df_nav)
hechos = sum(1 for r in df_nav.ruta if r in completados)
pct = (hechos / total_docs) if total_docs > 0 else 0.0

with st.sidebar:
    st.markdown(f"**{ASIGNATURA['titulo']}**")
    st.caption(ASIGNATURA["arquitectura"])
    st.divider()
    st.markdown("**Seguiment d'estudi**")
    st.progress(pct, text=f"{hechos} de {total_docs} documents ({pct*100:.0f}%)")
    if hechos > 0:
        if st.button("Reiniciar seguiment", use_container_width=True):
            st.session_state["completados"] = set()
            st.rerun()
    st.divider()
    st.page_link("vistas/chatbot.py", label="Assistent IA", icon=":material/chat:")
    st.page_link("vistas/quiz.py", label="Autoavaluació", icon=":material/fact_check:")
    st.page_link("vistas/laboratorio.py", label="Simulador Interactiu", icon=":material/science:")
    st.page_link("vistas/fichas.py", label="Guia Ràpida de Codi", icon=":material/terminal:")
    st.divider()
    if st.button("Tancar sessió", icon=":material/logout:", use_container_width=True):
        st.session_state.clear()
        st.rerun()

pagina.run()
