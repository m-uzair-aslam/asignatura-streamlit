import streamlit as st

from config import ASIGNATURA
from utils import (
    avis_personalitzat,
    cabecera_universitaria,
    escanear,
    html_limpio,
    obtener_historial_estudiant,
    obtener_progreso,
)

df = escanear()
completados = obtener_progreso()
hist = obtener_historial_estudiant()

cabecera_universitaria(
    kicker="Plataforma d'enginyeria i aprenentatge actiu",
    titulo=ASIGNATURA["titulo"],
    subtitulo=ASIGNATURA["descripcion"],
    meta=ASIGNATURA["arquitectura"],
)

total_docs = len(df)
hechos = sum(1 for r in df.ruta if r in completados)
pct_progreso = (hechos / total_docs * 100) if total_docs > 0 else 0
total_paginas = int(df.paginas.sum()) if not df.empty else 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Documents Docents", f"{hechos} / {total_docs}", f"{pct_progreso:.0f}% llegit")
c2.metric("Pàgines Indexades", total_paginas, f"~{int(df.minutos.sum()) if not df.empty else 0} min lectura")
c3.metric("Millor Nota de Test", f"{hist['millor_nota_test']:.1f} / 10", f"{hist['tests_completats']} tests fets")
c4.metric("Reptes de Codi", f"{len(hist['reptes_codi_superats'])} / 4", "Laboratori Python/FastAPI")
c5.metric("Simulacions Backend", hist["simulacions_executades"], "Peticions executades")

# Accés destacat a l'Assistent IA: targeta gran pròpia, no un enllaç més.
st.markdown(
    html_limpio(
        """
        <div class="chat-cta">
        <span class="chat-cta-kicker">Assistent IA de l'assignatura</span>
        <h2>Pregunta, entén i resol sense sortir d'aquí</h2>
        <p>L'assistent explica qualsevol concepte del temari i resol els problemes dels PDFs
        citant el fitxer i la pàgina exacta. Si una consulta no figura als apunts,
        busca la resposta a Internet automàticament.</p>
        <div class="chat-cta-prompts">
        <span>«Explica'm session_state amb un exemple»</span>
        <span>«Resol l'exercici 3 de FastAPI»</span>
        <span>«Què és un token JWT?»</span>
        </div>
        </div>
        """
    ),
    unsafe_allow_html=True,
)
cta_1, cta_2 = st.columns([1.4, 2.6])
with cta_1:
    if st.button("Parla amb l'Assistent IA", icon=":material/chat:", type="primary", use_container_width=True):
        st.switch_page("vistas/chatbot.py")
with cta_2:
    with st.popover("Quin mòdul em recomanes estudiar ara?", use_container_width=True):
        st.markdown("**Recomanació automàtica segons el teu estat actual:**")
        if hechos == 0:
            st.write("1. Comença llegint `Streamlit (Python).pdf` o `Desenvolupament Backend amb FastAPI.pdf` a **Apunts**.")
        elif hist["tests_completats"] == 0:
            st.write("2. Ja has començat a llegir documents. Fes un primer test de nivell Bàsic a **Autoavaluació i Reptes**.")
        elif len(hist["reptes_codi_superats"]) < 4:
            st.write("3. Entra a **Autoavaluació i Reptes -> Laboratori de Codi** i resol els 4 reptes pràctics.")
        else:
            st.write("Has completat lectures i reptes. Explora el **Simulador Backend** o el teu informe a **El Meu Recorregut**.")

st.divider()
st.markdown('<span class="section-eyebrow">Com començar</span>', unsafe_allow_html=True)
st.header("Posa en marxa les eines de l'assignatura")
st.write(
    "Tot el projecte funciona amb tres peces que es parlen per HTTP: **Unity (C#)** com a client 3D, "
    "**FastAPI (Python)** com a servidor amb la IA i **Streamlit (Python)** com a panell web. "
    "Segueix els passos en ordre i tindràs l'entorn complet funcionant al teu ordinador."
)
avis_personalitzat(
    "info",
    "Requisits previs",
    "Un ordinador amb Windows, macOS o Linux, connexió a Internet i uns 15 GB lliures "
    "(Unity és la part que més ocupa). No cal cap servidor extern: tot s'executa en local, "
    "a <code>127.0.0.1</code>.",
)

tab_python, tab_streamlit, tab_fastapi, tab_unity, tab_junt = st.tabs(
    ["1 · Python i l'entorn", "2 · Streamlit", "3 · FastAPI", "4 · Unity (C#)", "5 · Tot junt"]
)

with tab_python:
    st.markdown(html_limpio('<div class="tool-head"><span class="tool-num">1</span><h3>Python, VS Code i Git</h3></div>'), unsafe_allow_html=True)
    st.write("FastAPI i Streamlit són Python: el primer pas és tenir Python ben instal·lat, un editor còmode i Git per guardar versions del codi.")
    st.markdown(
        """
        1. **Python 3.11 o 3.12** des de [python.org](https://www.python.org/downloads/).
           A Windows, marca **«Add python.exe to PATH»** durant la instal·lació.
        2. **Visual Studio Code** des de [code.visualstudio.com](https://code.visualstudio.com/),
           amb les extensions **Python** i **Pylance**.
        3. **Git** des de [git-scm.com](https://git-scm.com/downloads), amb les opcions per defecte.
        """
    )
    st.markdown("**Comprova que tot respon** al terminal de VS Code:")
    st.code("python --version   # a Windows també pot ser: py --version\npip --version\ngit --version", language="bash")
    st.markdown("**Crea un entorn virtual per projecte**, perquè les llibreries no es barregin entre projectes:")
    st.code(
        "# Dins de la carpeta del projecte\n"
        "python -m venv .venv\n\n"
        "# Activa'l segons el teu sistema:\n"
        ".venv\\Scripts\\Activate.ps1   # Windows (PowerShell)\n"
        "source .venv/bin/activate      # macOS / Linux\n\n"
        "python -m pip install --upgrade pip",
        language="bash",
    )
    avis_personalitzat(
        "alerta",
        "Si PowerShell bloqueja l'activació",
        "Executa una sola vegada <code>Set-ExecutionPolicy -Scope CurrentUser RemoteSigned</code> "
        "i torna a activar l'entorn. Sabràs que funciona perquè el terminal mostrarà <code>(.venv)</code>.",
    )

with tab_streamlit:
    st.markdown(html_limpio('<div class="tool-head"><span class="tool-num">2</span><h3>Streamlit: el panell web</h3></div>'), unsafe_allow_html=True)
    st.write("Streamlit converteix un script de Python en una pàgina web interactiva, sense escriure HTML ni JavaScript. És l'eina amb què està fet aquest mateix portal.")
    st.markdown("**Instal·lació** (amb l'entorn virtual activat):")
    st.code("pip install streamlit", language="bash")
    st.markdown("**Primera prova.** Crea un fitxer `app.py`:")
    st.code(
        "import streamlit as st\n\n"
        "st.title(\"Hola, RAIA\")\n"
        "nom = st.text_input(\"Com et dius?\")\n"
        "if st.button(\"Saluda\"):\n"
        "    st.success(f\"Hola, {nom}!\")",
        language="python",
    )
    st.markdown("**Posa'l en marxa** i obre `http://localhost:8501`:")
    st.code("streamlit run app.py", language="bash")
    st.markdown(
        """
        - Cada interacció **reexecuta tot el script** de dalt a baix.
        - Guarda l'estat entre interaccions amb `st.session_state`.
        - Desa les dependències amb `pip freeze > requirements.txt`.
        """
    )

with tab_fastapi:
    st.markdown(html_limpio('<div class="tool-head"><span class="tool-num">3</span><h3>FastAPI: el servidor i la IA</h3></div>'), unsafe_allow_html=True)
    st.write("FastAPI és el backend: rep les peticions de Unity i d'Streamlit, valida les dades amb Pydantic, processa imatges i executa els models d'IA sobre Uvicorn.")
    st.markdown("**Instal·lació** (amb l'entorn virtual activat):")
    st.code("pip install fastapi \"uvicorn[standard]\" pydantic python-multipart requests pillow", language="bash")
    st.markdown("**Servidor mínim.** Crea un fitxer `main.py`:")
    st.code(
        "from fastapi import FastAPI\n\n"
        "app = FastAPI(title=\"RAIA\")\n\n"
        "@app.get(\"/estat\")\n"
        "def estat():\n"
        "    return {\"ok\": True, \"missatge\": \"Servidor en marxa\"}",
        language="python",
    )
    st.markdown("**Engega'l** i prova'l a `http://127.0.0.1:8000/docs`:")
    st.code("uvicorn main:app --reload --port 8000", language="bash")
    st.markdown(
        """
        - `/docs` és la **documentació interactiva (Swagger)**: prova cada ruta des del navegador.
        - `--reload` reinicia el servidor sol en guardar canvis.
        - Per crides des d'un altre origen, activa **CORS** amb `CORSMiddleware`.
        """
    )

with tab_unity:
    st.markdown(html_limpio('<div class="tool-head"><span class="tool-num">4</span><h3>Unity (C#): el client 3D</h3></div>'), unsafe_allow_html=True)
    st.write("Unity executa l'escena 3D i es comunica amb FastAPI per HTTP. `UnityWebRequest` ja ve de sèrie, sense llibreries externes.")
    st.markdown(
        """
        1. Instal·la **Unity Hub** des de [unity.com](https://unity.com/download) i crea un compte gratuït (Personal).
        2. Des del Hub, instal·la una versió **LTS** de l'editor amb el mòdul de la teva plataforma
           (i Android Build Support si provaràs al mòbil).
        3. Crea un projecte **3D** nou i obre'l; la primera obertura triga uns minuts.
        4. Edita C# amb **Visual Studio** o VS Code amb l'extensió **Unity**.
        """
    )
    st.markdown("**Comprovació ràpida:** amb FastAPI en marxa, aquest script imprimeix la resposta a la consola sense congelar l'escena:")
    st.code(
        "using System.Collections;\n"
        "using UnityEngine;\n"
        "using UnityEngine.Networking;\n\n"
        "public class ComprovacioServidor : MonoBehaviour\n"
        "{\n"
        "    IEnumerator Start()\n"
        "    {\n"
        "        using (UnityWebRequest peticio =\n"
        "               UnityWebRequest.Get(\"http://127.0.0.1:8000/estat\"))\n"
        "        {\n"
        "            yield return peticio.SendWebRequest();\n"
        "            Debug.Log(peticio.downloadHandler.text);\n"
        "        }\n"
        "    }\n"
        "}",
        language="csharp",
    )
    avis_personalitzat(
        "info",
        "Si proves des del mòbil",
        "<code>127.0.0.1</code> només funciona dins del mateix ordinador. Des d'un telèfon, "
        "fes servir la IP local de l'ordinador (per exemple <code>http://192.168.1.40:8000</code>) "
        "i engega Uvicorn amb <code>--host 0.0.0.0</code>.",
    )

with tab_junt:
    st.markdown(html_limpio('<div class="tool-head"><span class="tool-num">5</span><h3>Ordre d\'arrencada i comprovació final</h3></div>'), unsafe_allow_html=True)
    st.markdown(
        """
        1. **Activa l'entorn virtual** del projecte.
        2. **Engega FastAPI** en un terminal i deixa'l obert.
        3. **Engega Streamlit** en un segon terminal.
        4. **Obre Unity** i prem Play.
        """
    )
    st.code("uvicorn main:app --reload --port 8000   # terminal 1\nstreamlit run app.py                     # terminal 2", language="bash")
    st.markdown("**Llista de comprovació** abans de començar a programar:")
    st.markdown(
        """
        - [ ] `python --version` mostra 3.11 o 3.12 i el terminal mostra `(.venv)`.
        - [ ] `http://127.0.0.1:8000/estat` retorna `{"ok": true, ...}`.
        - [ ] `http://127.0.0.1:8000/docs` mostra la documentació interactiva.
        - [ ] `http://localhost:8501` mostra el panell d'Streamlit.
        - [ ] La consola d'Unity imprimeix la resposta del servidor sense errors.
        """
    )
    with st.expander("Problemes freqüents en començar"):
        st.markdown(
            """
            - **`ModuleNotFoundError`**: entorn virtual sense activar. Activa'l i reinstal·la amb `pip install -r requirements.txt`.
            - **«Address already in use»**: ja hi ha un servidor en aquell port. Tanca l'altre terminal o canvia el port.
            - **Unity no connecta però el navegador sí**: mateixa adreça i port, i que el tallafoc no bloquegi Python.
            - **Error 422 a FastAPI**: Pydantic ha rebutjat les dades; el detall diu quin camp falla.
            - **Streamlit no actualitza**: guarda el fitxer i prem **Rerun** a la cantonada superior dreta.
            """
        )

st.divider()
st.markdown('<span class="section-eyebrow">Explora la plataforma</span>', unsafe_allow_html=True)
st.header("Accés directe als mòduls")

a, b, c = st.columns(3)
with a.container(border=True):
    st.markdown('<span class="upc-tag-blue">GUIA DE L\'ESTUDIANT</span>', unsafe_allow_html=True)
    st.markdown("#### El Meu Recorregut i Expedient")
    st.write("El teu itinerari pas a pas: apunts i exercicis completats, notes als qüestionaris, reptes superats i quadern exportable.")
    st.page_link("vistas/recorregut.py", label="Obrir El Meu Recorregut", icon=":material/route:")
with b.container(border=True):
    st.markdown('<span class="upc-tag-blue">TESTS DINÀMICS + CODI EN VIU</span>', unsafe_allow_html=True)
    st.markdown("#### Autoavaluació i Reptes de Codi")
    st.write("Qüestionaris per dificultat que es renoven a cada intent, més un avaluador interactiu de codi.")
    st.page_link("vistas/quiz.py", label="Obrir Tests i Reptes de Codi", icon=":material/fact_check:")
with c.container(border=True):
    st.markdown('<span class="upc-tag-blue">LABORATORI BACKEND COMPLET</span>', unsafe_allow_html=True)
    st.markdown("#### Simulador d'Arquitectura Backend")
    st.write("El cicle complet Unity -> FastAPI -> IA -> Excel, consola Swagger, tokens JWT i concurrència `asyncio`.")
    st.page_link("vistas/laboratorio.py", label="Obrir Simulador Backend", icon=":material/science:")

d, e, f = st.columns(3)
with d.container(border=True):
    st.markdown('<span class="upc-tag">ARQUITECTURA DEL PROJECTE</span>', unsafe_allow_html=True)
    st.markdown("#### Mapa de l'Arquitectura")
    st.write("Com es connecten Unity, FastAPI i Streamlit: flux de dades i responsabilitats de cada capa.")
    st.page_link("vistas/mapa.py", label="Obrir Arquitectura", icon=":material/account_tree:")
with e.container(border=True):
    st.markdown('<span class="upc-tag">CODI COMENTAT PAS A PAS</span>', unsafe_allow_html=True)
    st.markdown("#### Guia Ràpida de Codi")
    st.write("Exemples progressius comentats línia per línia: Streamlit, FastAPI, la connexió entre tots dos i Unity.")
    st.page_link("vistas/fichas.py", label="Obrir Guia Ràpida de Codi", icon=":material/terminal:")
with f.container(border=True):
    st.markdown('<span class="upc-tag">BIBLIOTECA PDF</span>', unsafe_allow_html=True)
    st.markdown("#### Apunts i Exercicis Resolts")
    st.write("Els documents PDF oficials amb inspecció ràpida, visor integrat i cercador de text complet.")
    st.page_link("vistas/apuntes.py", label="Explorar Apunts i Exercicis", icon=":material/menu_book:")
