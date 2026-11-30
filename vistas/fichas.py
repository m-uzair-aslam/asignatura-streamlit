import streamlit as st

from utils import avis_personalitzat, cabecera_universitaria

cabecera_universitaria(
    kicker="MANUAL PRÀCTic D'INICIACIÓ · CODI EXPLICAT LÍNIA PER LÍNIA",
    titulo="Guia Ràpida de Codi per Començar des de Zero",
    subtitulo=(
        "Exemples senzills, progressius i totalment comentats línia per línia perquè entenguis exactament "
        "què fa cada instrucció i per què es posa, des del teu primer programa fins a la connexió completa."
    ),
)

t1, t2, t3, t4 = st.tabs([
    "1. Començar amb Streamlit (Pas a Pas)",
    "2. Començar amb FastAPI (Pas a Pas)",
    "3. Connectar Streamlit amb FastAPI",
    "4. Connectar Unity (C#) amb FastAPI",
])

# ---------------------------------------------------------------------------
# TAB 1: STREAMLIT DES DE ZERO
# ---------------------------------------------------------------------------
with t1:
    st.subheader("Bloc 1 · Com funciona Streamlit amb exemples senzills i comentats")
    avis_personalitzat(
        "info",
        "La regla d'or d'Streamlit que has de recordar sempre",
        "Cada vegada que toques un botó o escrius en una capsa de text, <strong>Streamlit torna a llegir i executar tot el fitxer Python des de la línia 1 fins al final</strong>.",
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Exemple 1.1 · El teu primer programa (Entrada i Sortida)")
        st.caption("Com demanar una dada a l'usuari, fer un càlcul i mostrar-lo:")
        st.code(
            """import streamlit as st

# 1. Posem el títol gran de la pàgina
st.title("La meva primera calculadora")

# 2. Dibuixem una capsa per introduir un número.
# El valor que l'usuari escrigui es guarda a la variable 'numero'.
numero = st.number_input("Introdueix un número:", value=10)

# 3. Fem el càlcul en Python normal
doble = numero * 2

# 4. Mostrem el resultat per pantalla (st.write funciona com un print)
st.write("El doble del número és:", doble)""",
            language="python",
        )

    with c2:
        st.markdown("#### Exemple 1.2 · Per què necessitem `st.session_state`?")
        st.caption("Com fer un comptador que NO torni a zero a cada clic:")
        st.code(
            """import streamlit as st

# 1. Com que el fitxer es torna a executar a cada clic, si poséssim
# "comptador = 0", sempre tornaria a zero!
# Per evitar-ho, el creem dins de st.session_state només la 1a vegada:
if "comptador" not in st.session_state:
    st.session_state.comptador = 0

# 2. Aquesta funció (Callback) s'executa just quan prems el botó,
# ABANS que Streamlit torni a llegir la pàgina de dalt a baix:
def sumar_un():
    st.session_state.comptador += 1

# 3. Connectem el botó amb la funció usant on_click (sense parèntesis!)
st.button("Sumar +1", on_click=sumar_un)

# 4. Mostrem el valor guardat a la memòria de la sessió
st.write("Valor actual:", st.session_state.comptador)""",
            language="python",
        )

    st.divider()
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("#### Exemple 1.3 · Quan fer servir un Formulari (`st.form`)?")
        st.caption("Per omplir diverses dades alhora sense que la web es recarregui a cada lletra:")
        st.code(
            """import streamlit as st

# 1. Tot el que està dins de 'with st.form' NO recarrega la pàgina
# mentre l'usuari ho va modificant:
with st.form("formulari_preu"):
    preu = st.number_input("Preu base (€):", value=100.0)
    descompte = st.slider("Descompte (%):", 0, 50, 10)

    # 2. La pàgina NOMÉS es reexecuta quan es prem aquest botó:
    enviat = st.form_submit_button("Calcular preu final")

# 3. Comprovem si l'usuari ha premut el botó d'enviar:
if enviat:
    final = preu * (1 - descompte / 100)
    st.success(f"Preu final: {final:.2f} €")""",
            language="python",
        )

    with c4:
        st.markdown("#### Exemple 1.4 · Memòria Cau (`cache_data` vs `cache_resource`)")
        st.caption("Com evitar repetir operacions lentes (com llegir un Excel o carregar una IA):")
        st.code(
            """import pandas as pd
import streamlit as st

# CASO A: @st.cache_data -> Per a TAULES, LLISTES o TEXTOS.
# Guarda el resultat a la RAM durant 60 segons (ttl=60) i dóna una
# CÒPIA NOVA a cada usuari perquè ningú modifiqui l'original:
@st.cache_data(ttl=60)
def carregar_taula():
    return pd.read_excel("obres.xlsx")

# CASO B: @st.cache_resource -> Per a MODELS D'IA o CONNEXIONS BD.
# Crea UN SOL OBJECTE a la RAM i tots els usuaris comparteixen el mateix:
@st.cache_resource
def carregar_model_pesat():
    return ElMeuModelIA()  # Només es carrega 1 vegada en arrencar""",
            language="python",
        )


# ---------------------------------------------------------------------------
# TAB 2: FASTAPI DES DE ZERO
# ---------------------------------------------------------------------------
with t2:
    st.subheader("Bloc 2 · Com funciona FastAPI amb exemples senzills i comentats")
    avis_personalitzat(
        "info",
        "Com s'engega un servidor FastAPI?",
        "Desa el codi a <code>api.py</code> i executa a la terminal: <code>python -m uvicorn api:app --reload --port 8000</code>. Si obres <code>http://127.0.0.1:8000/docs</code> veuràs el panell interactiu Swagger UI.",
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Exemple 2.1 · La teva primera API amb `GET` i Paràmetres")
        st.caption("Diferència clara entre Path Parameter (`{}`) i Query Parameter (`?`):")
        st.code(
            """from fastapi import FastAPI

# 1. Creem l'aplicació del servidor
app = FastAPI()

# 2. Ruta simple: quan algú entra a http://127.0.0.1:8000/estat
@app.get("/estat")
def consultar_estat():
    # FastAPI converteix aquest diccionari en JSON automàticament
    return {"missatge": "Servidor actiu"}

# 3. Ruta amb Path Parameter {id_obra} (obligatori a la URL)
# i Query Parameter 'detallat' (opcional després de ?, ex: /obres/1?detallat=true)
@app.get("/obres/{id_obra}")
def obtenir_obra(id_obra: int, detallat: bool = False):
    return {"id": id_obra, "mostrar_detalls": detallat}""",
            language="python",
        )

    with c2:
        st.markdown("#### Exemple 2.2 · Rebre i Validar Dades (`POST` amb Pydantic)")
        st.caption("Com validar automàticament que les dades rebudes siguin correctes:")
        st.code(
            """from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

# 1. Definim l'estructura exacta que ha de tenir el JSON que ens enviïn.
# Si envien un any negatiu o un títol buit, Pydantic ho rebutja sol amb error 422!
class ObraEntrada(BaseModel):
    titol: str = Field(..., min_length=3, max_length=100)
    any: int = Field(..., ge=0, le=2026)

# 2. Ruta POST que rep l'objecte ja validat per Pydantic
@app.post("/obres", status_code=201)
def crear_obra(obra: ObraEntrada):
    # Accedim als camps amb punt: obra.titol, obra.any
    return {"missatge": "Obra guardada", "titol_rebut": obra.titol}""",
            language="python",
        )

    st.divider()
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("#### Exemple 2.3 · Asincronia sense bloquejar el servidor (`asyncio.gather`)")
        st.caption("Per què NO s'ha d'usar `time.sleep()` dins d'`async def`:")
        st.code(
            """import asyncio
from fastapi import FastAPI

app = FastAPI()

# Función asíncrona que espera 2 segons SENSE congelar el servidor
async def llegir_sensor(nom: str):
    await asyncio.sleep(2.0)  # Allibera el servidor mentre espera
    return {nom: "OK"}

@app.get("/sensors")
async def consultar_tots():
    # asyncio.gather llança totes dues consultes ALHORA en paral·lel.
    # En lloc de trigar 2 + 2 = 4 segons, triga només 2 segons en total!
    s1, s2 = await asyncio.gather(llegir_sensor("A"), llegir_sensor("B"))
    return {"resultats": [s1, s2]}""",
            language="python",
        )

    with c4:
        st.markdown("#### Exemple 2.4 · Rebre una Imatge (`UploadFile`) sense esgotar la RAM")
        st.caption("Com llegir una fotografia enviada per Unity o Streamlit:")
        st.code(
            """import io
from PIL import Image
from fastapi import FastAPI, UploadFile, File, HTTPException

app = FastAPI()

@app.post("/process")
async def processar_foto(image: UploadFile = File(...)):
    # 1. Comprovem que el fitxer sigui realment una imatge
    if not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="No és una imatge")

    # 2. Llegim els bytes de forma asíncrona
    contingut = await image.read()

    # 3. Obrim la imatge des de la memòria RAM amb Pillow per saber-ne la mida
    img = Image.open(io.BytesIO(contingut))
    amplada, alcada = img.size
    return {"resolucio": f"{amplada}x{alcada} px"}""",
            language="python",
        )


# ---------------------------------------------------------------------------
# TAB 3: CONNECTAR STREAMLIT AMB FASTAPI
# ---------------------------------------------------------------------------
with t3:
    st.subheader("Bloc 3 · Com es comuniquen Streamlit (Frontend) i FastAPI (Backend)")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Exemple 3.1 · Fer una consulta `GET` o `POST` amb JSON des d'Streamlit")
        st.code(
            """import requests
import streamlit as st

URL_API = "http://127.0.0.1:8000/processar-text"

text_usuari = st.text_input("Escriu un text:")

if st.button("Enviar al Backend FastAPI"):
    try:
        # 1. Enviem una petició POST amb un JSON i límit de 5 segons
        resposta = requests.post(URL_API, json={"text": text_usuari}, timeout=5)

        # 2. Comprovem que no hi hagi errors HTTP (404, 422, 500...)
        resposta.raise_for_status()

        # 3. Llegim el JSON que ens retorna FastAPI
        dades = resposta.json()
        st.success(dades["resultat"])

    except requests.exceptions.RequestException:
        st.error("No s'ha pogut connectar amb el servidor FastAPI.")""",
            language="python",
        )

    with c2:
        st.markdown("#### Exemple 3.2 · Enviar un Fitxer o Imatge des d'Streamlit a FastAPI")
        st.code(
            """import requests
import streamlit as st

URL_API = "http://127.0.0.1:8000/fitxers"

# 1. Selector perquè l'usuari pugi un arxiu des del seu ordinador
fitxer = st.file_uploader("Tria una imatge", type=["png", "jpg"])

if st.button("Enviar fitxer") and fitxer is not None:
    # 2. Preparem el diccionari multipart amb el nom i els bytes del fitxer.
    # La clau "fitxer" ha de coincidir amb el nom de l'argument a FastAPI!
    paquet_files = {
        "fitxer": (fitxer.name, fitxer.getvalue(), fitxer.type)
    }

    # 3. L'enviem amb el paràmetre files=... (no json=...)
    resposta = requests.post(URL_API, files=paquet_files, timeout=10)
    st.write("Resposta del servidor:", resposta.json())""",
            language="python",
        )


# ---------------------------------------------------------------------------
# TAB 4: CONNECTAR UNITY (C#) AMB FASTAPI
# ---------------------------------------------------------------------------
with t4:
    st.subheader("Bloc 4 · Com connectar Unity (C#) amb FastAPI sense congelar l'escena 3D")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Exemple 4.1 · Petició `GET` senzilla amb Corutina (`yield return`)")
        st.code(
            """using System.Collections;
using UnityEngine;
using UnityEngine.Networking;

public class ExempleGetSimple : MonoBehaviour
{
    private void Start()
    {
        // 1. Iniciem la corutina un sol cop en arrencar (mai dins d'Update!)
        StartCoroutine(ConsultarBackend());
    }

    private IEnumerator ConsultarBackend()
    {
        // 2. Preparem la petició GET cap a l'adreça de FastAPI
        using (UnityWebRequest peticio = UnityWebRequest.Get("http://127.0.0.1:8000/estat"))
        {
            peticio.timeout = 10; // Màxim 10 segons d'espera

            // 3. Enviem la petició i pausem NOMÉS aquesta corutina.
            // L'escena 3D de Unity continua funcionant amb total fluïdesa!
            yield return peticio.SendWebRequest();

            // 4. Comprovem si la comunicació ha tingut èxit
            if (peticio.result == UnityWebRequest.Result.Success)
            {
                Debug.Log("JSON rebut: " + peticio.downloadHandler.text);
            }
            else
            {
                Debug.LogError("Error HTTP " + peticio.responseCode + ": " + peticio.error);
            }
        }
    }
}""",
            language="csharp",
        )

    with c2:
        st.markdown("#### Exemple 4.2 · Enviar i Rebre Objectes C# en JSON (`POST` amb `JsonUtility`)")
        st.code(
            """using System.Collections;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

// 1. Classes C# amb els mateixos noms de camps que espera i retorna FastAPI
[System.Serializable]
public class DadesEntrada { public int bateria; }

[System.Serializable]
public class DadesResposta { public string accio; public string missatge; }

public class ExemplePostJson : MonoBehaviour
{
    private IEnumerator EnviarBateria(int nivellBateria)
    {
        // 2. Convertim l'objecte C# a text JSON i després a un array de bytes UTF-8
        DadesEntrada entrada = new DadesEntrada { bateria = nivellBateria };
        string json = JsonUtility.ToJson(entrada);
        byte[] bytesCos = Encoding.UTF8.GetBytes(json);

        // 3. Creem la petició POST amb UploadHandlerRaw i DownloadHandlerBuffer
        using (UnityWebRequest peticio = new UnityWebRequest("http://127.0.0.1:8000/robot/decisio", "POST"))
        {
            peticio.uploadHandler = new UploadHandlerRaw(bytesCos);
            peticio.downloadHandler = new DownloadHandlerBuffer();
            peticio.SetRequestHeader("Content-Type", "application/json");

            yield return peticio.SendWebRequest();

            if (peticio.result == UnityWebRequest.Result.Success)
            {
                // 4. Convertim el text JSON de resposta en un objecte C#
                DadesResposta resp = JsonUtility.FromJson<DadesResposta>(peticio.downloadHandler.text);
                Debug.Log("Acció: " + resp.accio + " -> " + resp.missatge);
            }
        }
    }
}""",
            language="csharp",
        )
