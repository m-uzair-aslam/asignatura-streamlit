import streamlit as st

from config import ASIGNATURA
from utils import cabecera_universitaria, escanear, obtener_progreso

df = escanear()
completados = obtener_progreso()

cabecera_universitaria(
    kicker="PORTAL ACADÈMIC INTERACTIU",
    titulo=ASIGNATURA["titulo"],
    subtitulo=ASIGNATURA["descripcion"],
    meta=f'Arquitectura del Projecte: {ASIGNATURA["arquitectura"]}',
)

total_docs = len(df)
hechos = sum(1 for r in df.ruta if r in completados)
pct_progreso = (hechos / total_docs * 100) if total_docs > 0 else 0
total_paginas = int(df.paginas.sum()) if not df.empty else 0
tiempo_total_min = int(df.minutos.sum()) if not df.empty else 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Documents Totals", total_docs, f"{int((df.clave == 'apuntes').sum())} mòduls teòrics")
c2.metric("Col·leccions d'Exercicis", int((df.clave == "ejercicios").sum()), "Enunciats i solucions")
c3.metric("Pàgines Indexades", total_paginas, f"Lectura: ~{tiempo_total_min} min")
c4.metric("Progrés d'Estudi", f"{pct_progreso:.0f}%", f"{hechos} de {total_docs} completats")
c5.metric("Volum Documental", f"{df.kb.sum() / 1024:.1f} MB", "Indexat a l'assistent")

st.divider()

# Explorador interactiu de l'arquitectura a la mateixa pàgina d'inici
st.subheader("Explorador Interactiu dels Tres Blocs de l'Assignatura")
st.caption("Selecciona un bloc tecnològic per inspeccionar com es connecta amb la resta del projecte:")

bloc_actiu = st.segmented_control(
    "Bloc d'arquitectura",
    options=[
        "1. Entorn Immersiu 3D · Unity (C#)",
        "2. Servidor Central i IA · FastAPI (Python)",
        "3. Panell Web i Analítica · Streamlit (Python)",
    ],
    default="1. Entorn Immersiu 3D · Unity (C#)",
    label_visibility="collapsed",
)

with st.container(border=True):
    if bloc_actiu and bloc_actiu.startswith("1."):
        col_i1, col_i2 = st.columns([1.4, 1.6])
        with col_i1:
            st.markdown('<span class="upc-tag-blue">BLOC 1 · FRONTEND INTERACTIU 3D</span>', unsafe_allow_html=True)
            st.markdown("#### Unity (C#) i Comunicació HTTP Asíncrona")
            st.write(
                "Unity executa l'escena tridimensional i captura les accions de l'usuari (com fotografiar una obra "
                "o consultar l'estat d'un robot). Mitjançant `UnityWebRequest`, envia peticions HTTP `GET` i `POST` "
                "al servidor FastAPI sense congelar els fotogrames gràcies a l'ús de **corutines (`yield return`)** "
                "i mètodes **`async Awaitable`** (Unity 6)."
            )
            st.markdown("**Document de referència:** `Connexio entre Unity i FastAPI.pdf` (14 pàgines)")
        with col_i2:
            st.code(
                """// Exemple de consulta no bloquejant des de Unity (C#)
private IEnumerator ConsultarEstat()
{
    using (UnityWebRequest peticio = UnityWebRequest.Get("http://127.0.0.1:8000/estat"))
    {
        peticio.timeout = 10;
        yield return peticio.SendWebRequest();

        if (peticio.result == UnityWebRequest.Result.Success)
            Debug.Log("Resposta JSON: " + peticio.downloadHandler.text);
    }
}""",
                language="csharp",
            )
    elif bloc_actiu and bloc_actiu.startswith("2."):
        col_i1, col_i2 = st.columns([1.4, 1.6])
        with col_i1:
            st.markdown('<span class="upc-tag-blue">BLOC 2 · BACKEND I MOTOR D\'IA</span>', unsafe_allow_html=True)
            st.markdown("#### FastAPI, Pydantic, Asincronia i Seguretat JWT")
            st.write(
                "FastAPI actua com a cervell central sobre **Uvicorn (ASGI)**: valida automàticament les dades JSON "
                "amb **Pydantic (`BaseModel`, `Field`)**, rep imatges binàries en memòria RAM amb **`UploadFile`** "
                "i `Pillow`, executa models de visió per computador amb memòria cau **`@lru_cache` (SHA-256)** "
                "i protegeix les rutes amb **CORS, OAuth2 i Tokens JWT**."
            )
            st.markdown("**Document de referència:** `Desenvolupament Backend amb FastAPI.pdf` (50 pàgines)")
        with col_i2:
            st.code(
                """# Endpoint protegit amb recepció d'imatge i validació a FastAPI
@app.post("/process")
async def process_image(
    image: UploadFile = File(...),
    current_user: str = Depends(get_current_user)
):
    contents = await image.read()
    img = Image.open(io.BytesIO(contents))
    return {"usuari": current_user, "resolucio": f"{img.size[0]}x{img.size[1]} px"}""",
                language="python",
            )
    else:
        col_i1, col_i2 = st.columns([1.4, 1.6])
        with col_i1:
            st.markdown('<span class="upc-tag-blue">BLOC 3 · FRONTEND WEB I DADES</span>', unsafe_allow_html=True)
            st.markdown("#### Streamlit, Estat de Sessió, Memòria Cau i IA")
            st.write(
                "Streamlit permet construir panells interactius d'anàlisi, control i xat amb IA en Python. "
                "Gestiona el cicle de reexecució (*rerun*) combinant **`st.session_state`**, **callbacks (`on_click`)**, "
                "formularis (**`st.form`**), memòria cau de dades (**`@st.cache_data`**) i recursos compartits "
                "(**`@st.cache_resource`**), connectant-se amb FastAPI i models LLM (Groq / Ollama)."
            )
            st.markdown("**Documents de referència:** `Streamlit (Python).pdf` (61 pàg.) i `Integracio de Streamlit amb FastAPI.pdf` (19 pàg.)")
        with col_i2:
            st.code(
                """# Reutilització d'un model d'IA compartit en RAM a Streamlit
@st.cache_resource(show_spinner="Carregant model a la RAM...")
def carregar_model():
    return LinearRegression().fit(X_train, y_train)

model = carregar_model()
prediccio = model.predict([[rpm]])""",
                language="python",
            )

st.divider()
st.subheader("Mòduls i Eines Interactives del Portal")

a, b, c = st.columns(3)
with a.container(border=True):
    st.markdown('<span class="upc-tag-blue">EXPLICACIÓ I RESOLUCIÓ DE DUBTES</span>', unsafe_allow_html=True)
    st.markdown("#### Assistent IA de l'Assignatura")
    st.write(
        "Explica pas a pas qualsevol concepte teòric o resol els problemes dels PDFs citant el fitxer i la pàgina. "
        "Si un concepte no és als apunts, el cerca automàticament a Internet i t'ho indica."
    )
    st.page_link("vistas/chatbot.py", label="Obrir l'Assistent IA", icon=":material/chat:")

with b.container(border=True):
    st.markdown('<span class="upc-tag-blue">AVALUACIÓ FORMATIVA</span>', unsafe_allow_html=True)
    st.markdown("#### Qüestionari d'Autoavaluació")
    st.write(
        "Posa a prova els teus coneixements amb preguntes extretes directament dels apunts i exercicis "
        "d'Streamlit, FastAPI i Unity, amb correcció raonada i referència exacta."
    )
    st.page_link("vistas/quiz.py", label="Començar Autoavaluació", icon=":material/fact_check:")

with c.container(border=True):
    st.markdown('<span class="upc-tag-blue">LABORATORI PRÀCTIC</span>', unsafe_allow_html=True)
    st.markdown("#### Simulador d'Arquitectura")
    st.write(
        "Simula en viu les peticions HTTP de Unity a FastAPI (`/robot/decisio`), compara `time.sleep` vs "
        "`asyncio.gather` + cache SHA-256 i valida esquemes Pydantic sobre `obres.xlsx`."
    )
    st.page_link("vistas/laboratorio.py", label="Obrir Simulador Interactiu", icon=":material/science:")

d, e, f = st.columns(3)
with d.container(border=True):
    st.markdown('<span class="upc-tag">DOCUMENTACIÓ TEÒRICA</span>', unsafe_allow_html=True)
    st.markdown("#### Apunts de Teoria")
    st.write(
        "Accedeix als 4 manuals complets de l'assignatura amb visor PDF integrat, "
        "càlcul de temps de lectura i control de progrés."
    )
    st.page_link("vistas/apuntes.py", label="Consultar Apunts", icon=":material/menu_book:")

with e.container(border=True):
    st.markdown('<span class="upc-tag">PRÀCTICA I SOLUCIONARIS</span>', unsafe_allow_html=True)
    st.markdown("#### Exercicis i Solucions")
    st.write(
        "Enunciats oficials i solucionaris desenvolupats dels 10 problemes d'Streamlit "
        "i dels 10 problemes d'arquitectura Backend amb FastAPI."
    )
    st.page_link("vistas/ejercicios.py", label="Consultar Exercicis", icon=":material/assignment:")

with f.container(border=True):
    st.markdown('<span class="upc-tag">REFERÈNCIA TÈCNICA</span>', unsafe_allow_html=True)
    st.markdown("#### Guia Ràpida de Codi")
    st.write(
        "Recull interactiu amb totes les plantilles de codi Python i C# dels apunts: "
        "Corutines, `Awaitable`, `Pydantic`, `UploadFile`, `Depends`, `JWT` i `Callbacks`."
    )
    st.page_link("vistas/fichas.py", label="Obrir Guia de Codi", icon=":material/terminal:")
