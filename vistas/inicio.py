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

@st.dialog("Guia d'Arquitectura del Projecte (Unity + FastAPI + Streamlit)", width="large")
def modal_resum_arquitectura():
    st.markdown(
        "El projecte de l'assignatura connecta tres mòduls independents mitjançant el protocol HTTP i el format JSON:"
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        with st.container(border=True):
            st.markdown('<span class="upc-tag-blue">1. FRONTEND 3D</span>', unsafe_allow_html=True)
            st.markdown("#### Unity (C#)")
            st.write(
                "Executa l'entorn tridimensional. Captura imatges o dades de l'escena i les envia al servidor "
                "sense congelar els fotogrames utilitzant `UnityWebRequest`, corutines (`yield return`) o `Awaitable`."
            )
    with c2:
        with st.container(border=True):
            st.markdown('<span class="upc-tag-blue">2. BACKEND I IA</span>', unsafe_allow_html=True)
            st.markdown("#### FastAPI (Python)")
            st.write(
                "Reb les peticions sobre Uvicorn (ASGI), valida dades amb `Pydantic`, processa imatges en RAM amb "
                "`UploadFile`, executa models d'IA amb `@lru_cache` (SHA-256) i gestiona `obres.xlsx` i `JWT`."
            )
    with c3:
        with st.container(border=True):
            st.markdown('<span class="upc-tag-blue">3. PANELL WEB</span>', unsafe_allow_html=True)
            st.markdown("#### Streamlit (Python)")
            st.write(
                "Proporciona el panell de control, gràfics i xat amb IA. Conserva l'estat amb `st.session_state`, "
                "optimitza dades amb `@st.cache_data` i comparteix models amb `@st.cache_resource`."
            )
    avis_personalitzat(
        "info",
        "Consell d'estudi",
        "Pots provar tot aquest cicle en directe a l'apartat «Simulador Backend» sense instal·lar cap servidor extern.",
    )


cabecera_universitaria(
    kicker="PLATAFORMA D'ENGINYERIA I APRENENTATGE ACTIU",
    titulo=ASIGNATURA["titulo"],
    subtitulo=ASIGNATURA["descripcion"],
    meta=f"Arquitectura Tecnològica: {ASIGNATURA['arquitectura']}",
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

# Barra d'accions ràpides amb finestra emergent (popup modal)
bar1, bar2, bar3 = st.columns([2, 2, 2])
if bar1.button("Obrir Resum Visual de l'Arquitectura (Finestra Emergent)", use_container_width=True, type="primary"):
    modal_resum_arquitectura()

with bar2.popover("Quin mòdul em recomanes estudiar ara?", use_container_width=True):
    st.markdown("**Recomanació automàtica segons el teu estat actual:**")
    if hechos == 0:
        st.write("1. Comença llegint `Streamlit (Python).pdf` o `Desenvolupament Backend amb FastAPI.pdf` a **Apunts**.")
    elif hist["tests_completats"] == 0:
        st.write("2. Ja has començat a llegir documents. Fes un primer test de nivell Bàsic a **Autoavaluació i Reptes**.")
    elif len(hist["reptes_codi_superats"]) < 4:
        st.write("3. Entra a **Autoavaluació i Reptes -> Laboratori de Codi** i resol els 4 reptes pràctics de programació.")
    else:
        st.write("Has completat tant lectures com reptes. Explora el **Simulador Backend** o descarrega el teu informe a **El Meu Recorregut**.")

with bar3.popover("Canviar tema de colors en viu", use_container_width=True):
    st.write("Selecciona l'estil cromàtic de la plataforma:")
    nou_t = st.radio(
        "Tema",
        ["Blau Tecnològic", "Índigo Espacial", "Maragda Digital"],
        index=["Blau Tecnològic", "Índigo Espacial", "Maragda Digital"].index(
            st.session_state.get("tema_visual", "Blau Tecnològic")
        ),
        label_visibility="collapsed",
    )
    if nou_t != st.session_state.get("tema_visual"):
        st.session_state["tema_visual"] = nou_t
        st.rerun()

st.divider()

# Explorador interactiu de l'arquitectura a la pàgina d'inici
st.subheader("Explorador Interactiu dels Tres Pilars Tecnològics")
bloc_actiu = st.segmented_control(
    "Selecciona una capa del sistema per inspeccionar-ne el codi i les responsabilitats:",
    options=[
        "Capa 1 · Client 3D (Unity C#)",
        "Capa 2 · Servidor Backend i IA (FastAPI)",
        "Capa 3 · Panell Web i Memòria Cau (Streamlit)",
    ],
    default="Capa 1 · Client 3D (Unity C#)",
)

with st.container(border=True):
    if bloc_actiu and bloc_actiu.startswith("Capa 1"):
        col_i1, col_i2 = st.columns([1.3, 1.7])
        with col_i1:
            st.markdown('<span class="upc-tag-blue">CAPA 1 · CLIENT IMMERSIU 3D</span>', unsafe_allow_html=True)
            st.markdown("#### Unity (C#) i Peticions Asíncrones")
            st.write(
                "Unity captura esdeveniments de l'escena 3D i es comunica amb FastAPI via HTTP (`GET` i `POST`). "
                "Per evitar que l'escena es congeli mentre viatgen els paquets per la xarxa, utilitza **corutines "
                "(`IEnumerator` + `yield return`)** o **`async Awaitable`** (Unity 6) i serialitza les dades amb `JsonUtility`."
            )
            st.caption("Document: Connexio entre Unity i FastAPI.pdf")
        with col_i2:
            st.code(
                """// Corutina a Unity (C#): espera la resposta sense bloquejar els fotogrames
private IEnumerator ConsultarEstat()
{
    using (UnityWebRequest peticio = UnityWebRequest.Get("http://127.0.0.1:8000/estat"))
    {
        peticio.timeout = 10;
        yield return peticio.SendWebRequest(); // Pausa la corutina, no l'escena

        if (peticio.result == UnityWebRequest.Result.Success)
            Debug.Log("Resposta de FastAPI: " + peticio.downloadHandler.text);
    }
}""",
                language="csharp",
            )
    elif bloc_actiu and bloc_actiu.startswith("Capa 2"):
        col_i1, col_i2 = st.columns([1.3, 1.7])
        with col_i1:
            st.markdown('<span class="upc-tag-blue">CAPA 2 · SERVIDOR CENTRAL I IA</span>', unsafe_allow_html=True)
            st.markdown("#### FastAPI, Pydantic, UploadFile i JWT")
            st.write(
                "FastAPI valida les entrades amb **Pydantic** (retornant `422` si hi ha errors), processa imatges binàries "
                "amb **`UploadFile`** (fins a 1 MB en RAM abans d'usar disc), accelera la inferència d'IA amb **`@lru_cache` (SHA-256)** "
                "i protegeix les rutes amb **`Depends`**, **CORS** i **OAuth2 + Tokens JWT**."
            )
            st.caption("Document: Desenvolupament Backend amb FastAPI.pdf")
        with col_i2:
            st.code(
                """# Endpoint FastAPI amb validació de tipus MIME, lectura en RAM i Pillow
@app.post("/process")
async def process_image(image: UploadFile = File(...)):
    if not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Format no vàlid")
    contents = await image.read()
    amplada, alcada = Image.open(io.BytesIO(contents)).size
    return {"resolucio": f"{amplada}x{alcada} px", "mida_kb": round(len(contents)/1024, 1)}""",
                language="python",
            )
    else:
        col_i1, col_i2 = st.columns([1.3, 1.7])
        with col_i1:
            st.markdown('<span class="upc-tag-blue">CAPA 3 · FRONTEND WEB I DADES</span>', unsafe_allow_html=True)
            st.markdown("#### Streamlit, Estat de Sessió i Memòria Cau")
            st.write(
                "Streamlit reexecuta l'script de dalt a baix a cada interacció. Conserva les dades de cada pestanya a "
                "**`st.session_state`**, evita desfasaments amb **callbacks (`on_click`)**, retorna còpies de taules amb "
                "**`@st.cache_data`** i comparteix models pesats entre sessions amb **`@st.cache_resource`**."
            )
            st.caption("Documents: Streamlit (Python).pdf i Integracio de Streamlit amb FastAPI.pdf")
        with col_i2:
            st.code(
                """# Patró amb Callback a Streamlit: actualitza l'estat abans del rerun
if "peces" not in st.session_state:
    st.session_state.peces = 0

def incrementar():
    st.session_state.peces += 1

st.button("Revisar peça", on_click=incrementar)
st.write("Total revisat:", st.session_state.peces)""",
                language="python",
            )

st.divider()
st.subheader("Accés Directe als Mòduls de la Plataforma")

a, b, c = st.columns(3)
with a.container(border=True):
    st.markdown('<span class="upc-tag-blue">NOU · GUIA DE L\'ESTUDIANT</span>', unsafe_allow_html=True)
    st.markdown("#### El Meu Recorregut i Expedient")
    st.write(
        "Consulta el teu itinerari pas a pas: quins apunts i exercicis has completat, les teves notes "
        "als qüestionaris, els reptes de codi superats i el teu quadern de notes exportable."
    )
    st.page_link("vistas/recorregut.py", label="Obrir El Meu Recorregut", icon=":material/route:")

with b.container(border=True):
    st.markdown('<span class="upc-tag-blue">TESTS DINÀMICS + CODI EN VIU</span>', unsafe_allow_html=True)
    st.markdown("#### Autoavaluació i Reptes de Codi")
    st.write(
        "Qüestionaris classificats per dificultat (Bàsic, Intermedi, Avançat) que es renoven amb preguntes "
        "diferents a cada intent, més un avaluador interactiu on pots escriure i provar el teu codi."
    )
    st.page_link("vistas/quiz.py", label="Obrir Tests i Reptes de Codi", icon=":material/fact_check:")

with c.container(border=True):
    st.markdown('<span class="upc-tag-blue">LABORATORI BACKEND COMPLET</span>', unsafe_allow_html=True)
    st.markdown("#### Simulador d'Arquitectura Backend")
    st.write(
        "Inspecciona el cicle de vida complet de 7 passos (Unity -> FastAPI -> IA -> Excel), prova una consola "
        "Swagger interactiva (`GET/POST/PUT/DELETE`), tokens JWT + Bcrypt i concurrència `asyncio`."
    )
    st.page_link("vistas/laboratorio.py", label="Obrir Simulador Backend", icon=":material/science:")

d, e, f = st.columns(3)
with d.container(border=True):
    st.markdown('<span class="upc-tag">EXPLICACIÓ I RESOLUCIÓ</span>', unsafe_allow_html=True)
    st.markdown("#### Assistent IA de l'Assignatura")
    st.write(
        "Explica qualsevol concepte teòric i resol els problemes dels PDFs citant fitxer i pàgina, "
        "amb cerca automàtica a Internet quan una consulta no figura al temari."
    )
    st.page_link("vistas/chatbot.py", label="Consultar l'Assistent IA", icon=":material/chat:")

with e.container(border=True):
    st.markdown('<span class="upc-tag">CODI COMENTAT PAS A PAS</span>', unsafe_allow_html=True)
    st.markdown("#### Guia Ràpida de Codi")
    st.write(
        "Exemples senzills i progressius comentats línia per línia per començar des de zero amb "
        "Streamlit, FastAPI, la connexió entre tots dos i les peticions des de Unity."
    )
    st.page_link("vistas/fichas.py", label="Obrir Guia Ràpida de Codi", icon=":material/terminal:")

with f.container(border=True):
    st.markdown('<span class="upc-tag">BIBLIOTECA PDF</span>', unsafe_allow_html=True)
    st.markdown("#### Apunts i Exercicis Resolts")
    st.write(
        "Accedeix als 8 documents PDF oficials (193 pàgines) amb finestra emergent d'inspecció ràpida, "
        "visor integrat i cercador de text complet."
    )
    st.page_link("vistas/apuntes.py", label="Explorar Apunts i Exercicis", icon=":material/menu_book:")
