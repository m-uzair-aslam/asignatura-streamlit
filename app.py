import hmac
import time

import streamlit as st

from config import ASIGNATURA
from utils import (
    TEMES_VISUALS,
    avis_personalitzat,
    escanear,
    html_limpio,
    inyectar_css,
    obtener_historial_estudiant,
    obtener_progreso,
)

st.set_page_config(
    page_title=ASIGNATURA["corto"],
    page_icon=":material/school:",
    layout="wide",
)

if "tema_visual" not in st.session_state:
    st.session_state["tema_visual"] = "Blau Tecnològic"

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
    _, centro, _ = st.columns([1.1, 1.6, 1.1])
    with centro:
        st.markdown("<div style='height: 2.5rem;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(
                html_limpio(
                    f"""
                    <div style="text-align:center; padding: 0.8rem 0.5rem 0.4rem 0.5rem;">
                    <span class="upc-tag-blue">{ASIGNATURA['arquitectura']}</span>
                    <h2 style="margin: 0.6rem 0 0.35rem 0; font-size: 2.1rem; letter-spacing: -0.035em; line-height: 1.08;">{ASIGNATURA['titulo']}</h2>
                    <p style="color:#475569; font-size:0.92rem; margin:0 0 0.8rem 0;">{ASIGNATURA['descripcion']}</p>
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )
            if real is None:
                avis_personalitzat("error", "Configuració pendent", "Falta definir PASSWORD a Secrets.")
                st.stop()
            intentos = st.session_state.get("intentos", 0)
            if intentos >= 5:
                avis_personalitzat("error", "Accés bloquejat temporalment", "Massa intents fallits. Recarrega la pàgina.")
                st.stop()
            with st.form("login_form"):
                clave = st.text_input("Clau d'accés", type="password", placeholder="Introdueix la contrasenya...")
                enviar = st.form_submit_button("Entrar a la plataforma", use_container_width=True, type="primary")
            if enviar:
                if hmac.compare_digest(clave.encode(), real.encode()):
                    st.session_state["autenticado"] = True
                    st.toast("Sessió iniciada correctament.")
                    st.rerun()
                st.session_state["intentos"] = intentos + 1
                time.sleep(0.6)
                avis_personalitzat("error", "Contrasenya incorrecta", "Verifica la clau d'accés i torna-ho a provar.")
    st.stop()


puerta()

paginas = {
    "": [
        st.Page("vistas/inicio.py", title="Inici", icon=":material/home:", default=True),
        st.Page("vistas/recorregut.py", title="El Meu Recorregut", icon=":material/route:"),
    ],
    "Material Docent": [
        st.Page("vistas/apuntes.py", title="Apunts", icon=":material/menu_book:"),
        st.Page("vistas/ejercicios.py", title="Exercicis", icon=":material/assignment:"),
        st.Page("vistas/fichas.py", title="Guia de Codi", icon=":material/terminal:"),
    ],
    "Laboratori i IA": [
        st.Page("vistas/chatbot.py", title="Assistent IA", icon=":material/chat:"),
        st.Page("vistas/quiz.py", title="Autoavaluació i Reptes", icon=":material/fact_check:"),
        st.Page("vistas/laboratorio.py", title="Simulador Backend", icon=":material/science:"),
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
hist = obtener_historial_estudiant()
total_docs = len(df_nav)
hechos = sum(1 for r in df_nav.ruta if r in completados)
pct = (hechos / total_docs) if total_docs > 0 else 0.0

with st.sidebar:
    st.markdown(f"**{ASIGNATURA['titulo']}**")
    st.caption(ASIGNATURA["arquitectura"])
    st.divider()

    tema_sel = st.selectbox(
        "Paleta visual de la interfície",
        list(TEMES_VISUALS.keys()),
        index=list(TEMES_VISUALS.keys()).index(st.session_state["tema_visual"]),
    )
    if tema_sel != st.session_state["tema_visual"]:
        st.session_state["tema_visual"] = tema_sel
        st.rerun()

    st.divider()
    st.markdown("**Resum del teu expedient**")
    st.progress(pct, text=f"Lectures: {hechos}/{total_docs} ({pct*100:.0f}%)")
    c_s1, c_s2 = st.columns(2)
    c_s1.metric("Millor Test", f"{hist['millor_nota_test']:.1f}")
    c_s2.metric("Reptes Codi", f"{len(hist['reptes_codi_superats'])}/4")

    if st.button("Parla amb l'Assistent IA", icon=":material/chat:", type="primary", use_container_width=True):
        st.switch_page("vistas/chatbot.py")
    st.page_link("vistas/recorregut.py", label="Obrir El Meu Recorregut", icon=":material/route:")
    st.page_link("vistas/quiz.py", label="Tests i Reptes de Codi", icon=":material/fact_check:")
    st.page_link("vistas/laboratorio.py", label="Simulador Backend Complet", icon=":material/science:")

    st.divider()
    if st.button("Tancar sessió", icon=":material/logout:", use_container_width=True):
        st.session_state.clear()
        st.rerun()

pagina.run()
