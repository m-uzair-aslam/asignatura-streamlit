import streamlit as st

from utils import cabecera_universitaria

cabecera_universitaria(
    kicker="DOCUMENTACIÓ TÈCNICA DE REFERÈNCIA",
    titulo="Guia Ràpida d'Arquitectura i Patrons de Codi",
    subtitulo=(
        "Síntesi estructurada dels patrons de programació, comandes i arquitectures presentats als "
        "quatre mòduls teòrics de l'assignatura: Streamlit, FastAPI, Integració Streamlit-FastAPI i Connexió Unity-FastAPI."
    ),
)

t1, t2, t3, t4 = st.tabs([
    "1. Streamlit: Estat, Memòria Cau i Flux",
    "2. FastAPI: Endpoints, Pydantic i Async",
    "3. FastAPI: Seguretat, JWT, Imatges i Cache",
    "4. Unity (C#) + FastAPI: HTTP i Corutines",
])

with t1:
    st.subheader("Cicle d'execució, Estat de Sessió i Memòria Cau a Streamlit")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Diferència entre mecanismes d'estat i memòria")
        st.table(
            {
                "Mecanisme": [
                    "Variable normal",
                    "st.session_state",
                    "@st.cache_data",
                    "@st.cache_resource",
                ],
                "Comportament a cada Rerun": [
                    "Es torna a inicialitzar a cada execució del programa.",
                    "Conserva el valor dins de la mateixa pestanya/sessió.",
                    "Guarda dades serialitzables i retorna una còpia nova a cada Cache Hit.",
                    "Patró Singleton: comparteix una única instància a la RAM entre tots els usuaris (models d'IA, BD).",
                ],
            }
        )
    with c2:
        st.markdown("#### Patró de Comptador amb Callback (`on_click`)")
        st.code(
            """import streamlit as st

if "peces" not in st.session_state:
    st.session_state.peces = 0

def revisar():
    # S'executa ABANS de reexecutar el fitxer de dalt a baix
    st.session_state.peces += 1

st.button("Revisar una peça", on_click=revisar)
st.write("Peces revisades:", st.session_state.peces)""",
            language="python",
        )

    st.markdown("#### Invalidació de memòria cau i recàrrega immediata (`clear()` + `st.rerun()`)")
    st.code(
        """@st.cache_data(ttl=300)
def consultar_preus():
    return llegir_preus_del_servidor()

preus = consultar_preus()
st.dataframe(preus)

if st.button("Actualitzar ara"):
    consultar_preus.clear()
    st.rerun()  # Imprescindible per actualitzar la pantalla immediatament""",
        language="python",
    )

with t2:
    st.subheader("Definició de Rutes, Validació amb Pydantic i Concurrència Asíncrona")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Validació estricta amb `BaseModel` i `Field`")
        st.code(
            """from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

class ObraEntrada(BaseModel):
    titol: str = Field(..., min_length=3, max_length=100)
    autor: str = Field(..., min_length=2)
    any: int = Field(..., ge=0, le=2026)

@app.post("/obres", status_code=status.HTTP_201_CREATED)
async def crear_obra(obra: ObraEntrada):
    return {"missatge": "Creat correctament", "dades": obra.model_dump()}""",
            language="python",
        )
    with c2:
        st.markdown("#### Execució concurrent no bloquejant (`asyncio.gather`)")
        st.code(
            """import asyncio
from fastapi import FastAPI

app = FastAPI()

async def sensor_a(id_s: int):
    await asyncio.sleep(2.0)  # No bloqueja l'Event Loop d'Uvicorn
    return {"id": id_s, "pressio": 101.3}

async def sensor_b(id_s: int):
    await asyncio.sleep(2.0)
    return {"id": id_s, "temperatura": 24.5}

@app.get("/telemetria-optima/{id_sensor}")
async def obtenir_telemetria(id_sensor: int):
    # Temps total: 2 segons en comptes de 4 segons
    a, b = await asyncio.gather(sensor_a(id_sensor), sensor_b(id_sensor))
    return {"a": a, "b": b}""",
            language="python",
        )

with t3:
    st.subheader("CORS, OAuth2 + JWT, Injecció de Dependències i `UploadFile`")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Recepció d'imatges a la RAM amb `UploadFile` i `Pillow`")
        st.code(
            """import io
from PIL import Image
from fastapi import FastAPI, UploadFile, File, HTTPException

app = FastAPI()

@app.post("/carregar-obra")
async def carregar_obra(image: UploadFile = File(...)):
    if not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="No és una imatge vàlida")
    contents = await image.read()
    img = Image.open(io.BytesIO(contents))
    amplada, alcada = img.size
    with open(f"captures/{image.filename}", "wb") as f:
        f.write(contents)
    return {"resolucio": f"{amplada}x{alcada}", "format": img.format}""",
            language="python",
        )
    with c2:
        st.markdown("#### Memòria cau d'inferència IA sobre imatges (`@lru_cache` + `SHA-256`)")
        st.code(
            """import hashlib
import time
from functools import lru_cache
from fastapi import FastAPI, UploadFile, File

app = FastAPI()

@lru_cache(maxsize=64)
def predir_monument_amb_cache(hash_imatge: str) -> str:
    time.sleep(2.0)  # Simula inferència pesada a la GPU/CPU
    return "Sagrada Família"

@app.post("/inferencia-intel·ligent")
async def inferencia(image: UploadFile = File(...)):
    contingut = await image.read()
    resum_sha256 = hashlib.sha256(contingut).hexdigest()
    monument = predir_monument_amb_cache(resum_sha256)
    return {"hash": resum_sha256, "prediccio": monument}""",
            language="python",
        )

with t4:
    st.subheader("Client HTTP a Unity (C#) amb `UnityWebRequest`, Corutines i `Awaitable`")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Petició POST amb JSON mitjançant Corutina (`yield return`)")
        st.code(
            """using System.Collections;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

[System.Serializable]
public class PeticioRobot { public int bateria; }

[System.Serializable]
public class DecisioRobot { public string accio; public string missatge; }

public class ClientRobotAPI : MonoBehaviour
{
    private const string UrlApi = "http://127.0.0.1:8000/robot/decisio";

    private IEnumerator ConsultarDecisio(int bateria)
    {
        string json = JsonUtility.ToJson(new PeticioRobot { bateria = bateria });
        byte[] cos = Encoding.UTF8.GetBytes(json);

        using (UnityWebRequest peticio = new UnityWebRequest(UrlApi, "POST"))
        {
            peticio.uploadHandler = new UploadHandlerRaw(cos);
            peticio.downloadHandler = new DownloadHandlerBuffer();
            peticio.SetRequestHeader("Content-Type", "application/json");
            peticio.timeout = 10;

            yield return peticio.SendWebRequest();

            if (peticio.result == UnityWebRequest.Result.Success)
            {
                DecisioRobot d = JsonUtility.FromJson<DecisioRobot>(peticio.downloadHandler.text);
                Debug.Log("Acció: " + d.accio + " | " + d.missatge);
            }
        }
    }
}""",
            language="csharp",
        )
    with c2:
        st.markdown("#### Alternativa moderna a Unity 6 (`async Awaitable` + Fil de treball)")
        st.code(
            """using UnityEngine;
using UnityEngine.Networking;

public class ClientAsyncUnity6 : MonoBehaviour
{
    private async Awaitable ConsultarEstatAsync()
    {
        using (UnityWebRequest peticio = UnityWebRequest.Get("http://127.0.0.1:8000/estat"))
        {
            await peticio.SendWebRequest();
            if (peticio.result == UnityWebRequest.Result.Success)
                Debug.Log(peticio.downloadHandler.text);
        }
    }

    private async Awaitable CalculPesatEnFilDeTreball(float[] mesures)
    {
        await Awaitable.BackgroundThreadAsync();
        int total = 0;
        foreach (float m in mesures) if (m > 50) total++;
        await Awaitable.MainThreadAsync();
        Debug.Log("Total: " + total);
    }
}""",
            language="csharp",
        )
