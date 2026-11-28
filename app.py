import hmac
import time

import streamlit as st

from config import ASIGNATURA
from utils import BASE, escanear, inyectar_css, obtener_progreso

st.set_page_config(
    page_title=f'{ASIGNATURA["corto"]} · IA & Realidad Aumentada',
    page_icon=":material/view_in_ar:",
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
    _, centro, _ = st.columns([1, 2.2, 1])
    with centro:
        portada = BASE / "assets" / "portada.png"
        if portada.exists():
            st.image(str(portada))
        st.markdown(
            f"""
            <div class="raia-hero">
                <span class="raia-badge">PORTAL ACADÉMICO</span>
                <span class="raia-badge">AR + AI</span>
                <h1>{ASIGNATURA["titulo"]}</h1>
                <p>Acceso exclusivo para estudiantes matriculados en la asignatura.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if real is None:
            st.error("La contraseña no está configurada (falta PASSWORD en Secrets).")
            st.stop()
        intentos = st.session_state.get("intentos", 0)
        if intentos >= 5:
            st.error("Demasiados intentos. Recarga la página.")
            st.stop()
        with st.form("login"):
            clave = st.text_input("Contraseña de acceso", type="password")
            enviar = st.form_submit_button("Entrar al Campus AR/IA", use_container_width=True)
        if enviar:
            if hmac.compare_digest(clave.encode(), real.encode()):
                st.session_state["autenticado"] = True
                st.rerun()
            st.session_state["intentos"] = intentos + 1
            time.sleep(1)
            st.error("Contraseña incorrecta.")
    st.stop()


puerta()

paginas = {
    "": [
        st.Page("vistas/inicio.py", title="Inicio", icon=":material/view_in_ar:", default=True),
    ],
    "Material": [
        st.Page("vistas/apuntes.py", title="Apuntes", icon=":material/menu_book:"),
        st.Page("vistas/ejercicios.py", title="Ejercicios", icon=":material/edit_note:"),
    ],
    "IA & Práctica": [
        st.Page("vistas/chatbot.py", title="Chatbot IA", icon=":material/smart_toy:"),
        st.Page("vistas/quiz.py", title="Quiz AR/IA", icon=":material/quiz:"),
    ],
    "Explorar": [
        st.Page("vistas/buscar.py", title="Buscar", icon=":material/search:"),
        st.Page("vistas/mapa.py", title="Mapa 3D/Grafo", icon=":material/account_tree:"),
        st.Page("vistas/estadisticas.py", title="Estadísticas", icon=":material/monitoring:"),
    ],
}
pagina = st.navigation(paginas, position="top")

df_nav = escanear()
completados = obtener_progreso()
total_docs = len(df_nav)
hechos = sum(1 for r in df_nav.ruta if r in completados)
pct = (hechos / total_docs) if total_docs > 0 else 0.0

with st.sidebar:
    st.markdown(f"### 🥽 {ASIGNATURA['corto']}")
    st.caption(ASIGNATURA["titulo"])
    st.divider()
    st.markdown("**📊 Tu progreso de estudio**")
    st.progress(pct, text=f"{hechos}/{total_docs} documentos ({pct*100:.0f}%)")
    if hechos > 0:
        if st.button("Reiniciar progreso", use_container_width=True):
            st.session_state["completados"] = set()
            st.rerun()
    st.divider()
    st.page_link("vistas/chatbot.py", label="Preguntar al Chatbot IA", icon=":material/smart_toy:")
    st.page_link("vistas/quiz.py", label="Autoevaluación Quiz", icon=":material/quiz:")
    st.divider()
    if st.button("Cerrar sesión", icon=":material/logout:", use_container_width=True):
        st.session_state.clear()
        st.rerun()

pagina.run()
