import hmac
import time

import streamlit as st

from config import ASIGNATURA
from utils import BASE, inyectar_css

st.set_page_config(page_title=ASIGNATURA["corto"], page_icon=":material/school:", layout="wide")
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
        portada = BASE / "assets" / "portada.png"
        if portada.exists():
            st.image(str(portada))
        st.title(ASIGNATURA["titulo"])
        st.caption("Acceso restringido a los estudiantes de la asignatura.")
        if real is None:
            st.error("La contraseña no está configurada (falta PASSWORD en Secrets).")
            st.stop()
        intentos = st.session_state.get("intentos", 0)
        if intentos >= 5:
            st.error("Demasiados intentos. Recarga la página.")
            st.stop()
        with st.form("login"):
            clave = st.text_input("Contraseña", type="password")
            enviar = st.form_submit_button("Entrar")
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
    "": [st.Page("vistas/inicio.py", title="Inicio", icon=":material/home:", default=True)],
    "Material": [
        st.Page("vistas/apuntes.py", title="Apuntes", icon=":material/menu_book:"),
        st.Page("vistas/ejercicios.py", title="Ejercicios", icon=":material/edit_note:"),
    ],
    "Explorar": [
        st.Page("vistas/buscar.py", title="Buscar", icon=":material/search:"),
        st.Page("vistas/mapa.py", title="Mapa", icon=":material/account_tree:"),
        st.Page("vistas/estadisticas.py", title="Estadísticas", icon=":material/bar_chart:"),
    ],
}
pagina = st.navigation(paginas, position="top")

with st.sidebar:
    st.caption(ASIGNATURA["titulo"])
    if st.button("Cerrar sesión"):
        st.session_state.clear()
        st.rerun()

pagina.run()