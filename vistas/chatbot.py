import json
from datetime import datetime
import re
from uuid import uuid4

import streamlit as st

from utils import (
    buscar_contexto_relevante,
    buscar_en_internet,
    cabecera_universitaria,
    consultar_ia_gratis,
    escanear,
    extraer_terminos_consulta,
    normalizar,
    obtener_fragmentos_corpus,
)

cabecera_universitaria(
    kicker="ASSISTENT DOCENT INTEL·LIGENT",
    titulo="Assistent de Consulta i Resolució de Dubtes",
    subtitulo=(
        "Fes qualsevol pregunta sobre la teoria, el codi o els problemes de l'assignatura. "
        "L'assistent t'explica el concepte de forma pedagògica indicant en quin fitxer i pàgina es troba, "
        "i si preguntes per un tema que no apareix als documents de la web, el cerca a Internet i t'avisa explícitament."
    ),
)

# Detectar claus configurades de manera privada a secrets.toml (mai públiques)
secret_groq = ""
secret_gemini = ""
try:
    secret_groq = str(st.secrets.get("GROQ_API_KEY", ""))
    secret_gemini = str(st.secrets.get("GEMINI_API_KEY", ""))
except Exception:
    pass

# Base de coneixement explicativa completa en català (cobreix tots els conceptes i problemes dels 8 PDFs)
BASE_EXPLICATIVA_COMPLETA = [
    {
        "claus": ["fastapi", "backend", "api rest", "uvicorn", "starlette", "asgi", "swagger", "redoc", "endpoint", "crud"],
        "titol": "Què és FastAPI i quin rol té al projecte?",
        "font": "`Desenvolupament Backend amb FastAPI.pdf` (pàg. 1-6) i `Integracio de Streamlit amb FastAPI.pdf` (pàg. 1-3)",
        "explicacio": (
            "**FastAPI** és un framework modern de Python d'alt rendiment dissenyat per construir **APIs REST** (el *backend* o cervell del sistema).\n\n"
            "**Per què s'utilitza en aquesta assignatura?**\n"
            "1. **Pont universal en una arquitectura desacoblada**: Permet que l'entorn 3D de **Unity (C#)** i el panell web d'**Streamlit (Python)** es comuniquin amb el servidor mitjançant peticions HTTP (`GET`, `POST`, `PUT`, `DELETE`) intercanviant dades en format **JSON**, sense compartir memòria ni compiladors.\n"
            "2. **Asincronia nativa sobre ASGI**: S'executa sobre el servidor **Uvicorn** i **Starlette**, la qual cosa permet gestionar múltiples peticions concurrents (com transferències d'imatges) sense bloquejar el servidor gràcies a `async def` i `await`.\n"
            "3. **Validació automàtica amb Pydantic**: Utilitza els *type hints* de Python per comprovar totes les dades d'entrada. Si un client envia una dada errònia, retorna automàticament un error **HTTP 422 Unprocessable Entity**.\n"
            "4. **Documentació interactiva automàtica**: Genera automàticament **Swagger UI** a la ruta `/docs` (per provar els endpoints des del navegador amb el botó *Try it out*) i **ReDoc** a `/redoc`.\n"
            "5. **Integració directa amb models d'IA**: Com que és Python natiu, permet carregar models de visió per computador o xarxes neuronals (PyTorch, TensorFlow, YOLO, Pillow) directament a la memòria del servidor."
        ),
        "codi": (
            "from fastapi import FastAPI\n\n"
            "app = FastAPI(title=\"Servidor Central RAIA\")\n\n"
            "@app.get(\"/estat\")\n"
            "def consultar_estat():\n"
            "    return {\"missatge\": \"Connexió amb FastAPI correcta.\"}\n\n"
            "# S'executa a la terminal amb: python -m uvicorn main:app --reload"
        ),
    },
    {
        "claus": ["streamlit", "frontend", "websocket", "tornado", "appsession", "scriptrunner", "rerun", "reexecucio"],
        "titol": "Què és Streamlit i com funciona el seu model d'execució?",
        "font": "`Streamlit (Python).pdf` (pàg. 1-5, 39) i `Solucions Exercicis Streamlit.pdf` (Solució 1)",
        "explicacio": (
            "**Streamlit** és un framework de Python que converteix scripts de dades i models d'IA en aplicacions web interactives sense necessitat de programar HTML, CSS o JavaScript manualment.\n\n"
            "**Com funciona internament (Arquitectura i Cicle de Vida)?**\n"
            "1. **Arquitectura Client-Servidor amb WebSockets**: Quan executes `streamlit run app.py`, s'aixeca un servidor basat en **Tornado**. El navegador (client) i el servidor mantenen un canal bidireccional obert mitjançant **WebSockets**.\n"
            "2. **Sessió independent (`AppSession`)**: Cada pestanya del navegador que obre la web crea una sessió aïllada amb el seu propi fil d'execució (`ScriptRunner`).\n"
            "3. **Model de reexecució completa (*Rerun*)**: A diferència de FastAPI (que només executa la funció de la ruta cridada), **cada vegada que l'usuari toca un botó o mou un filtre a Streamlit, el servidor torna a executar tot el fitxer `.py` sencer de dalt a baix**.\n"
            "4. **Conseqüència clau**: En cada reexecució, les **variables normals** es tornen a inicialitzar des de zero, mentre que **`st.session_state`** conserva els valors d'aquella pestanya i la **memòria cau (`@st.cache_data` / `@st.cache_resource`)** evita repetir càlculs pesats."
        ),
        "codi": "",
    },
    {
        "claus": ["session_state", "estat de sessio", "comptador", "callback", "on_click", "form", "formulari", "stop"],
        "titol": "Gestió de l'Estat de Sessió (`st.session_state`), Callbacks (`on_click`) i Formularis (`st.form`)",
        "font": "`Streamlit (Python).pdf` (pàg. 5-14) i `Solucions Exercicis Streamlit.pdf` (Solucions 1, 2 i 6)",
        "explicacio": (
            "Com que Streamlit reexecuta tot el fitxer Python a cada interacció, disposem de tres mecanismes amb funcions ben diferenciades:\n\n"
            "1. **`st.session_state` (Estat de sessió)**: ÉS un diccionari temporal associat a la pestanya actual del navegador que conserva les dades entre reexecucions. Si recarregues la pàgina del navegador o tanques la pestanya, l'estat de sessió es reinicia (no és una base de dades permanent).\n"
            "2. **Callback (`on_click` / `on_change`)**: Si mostres un valor amb `st.write()` *abans* del botó que l'incrementa, en prémer el botó es mostrarà el valor antic. Un **callback** resol això perquè Streamlit segueix aquest ordre: **1) Actualitza l'entrada a `session_state`, 2) Executa la funció callback, i 3) Torna a executar el fitxer de dalt a baix**. Així tota la pàgina ja llegeix la dada nova.\n"
            "3. **Formulari (`st.form`)**: Agrupa diversos controls d'entrada perquè l'usuari els pugui modificar sense provocar una reexecució a cada canvi individual. Els valors es queden al navegador fins que es prem `st.form_submit_button()`."
        ),
        "codi": (
            "if \"peces\" not in st.session_state:\n"
            "    st.session_state.peces = 0\n\n"
            "def revisar():\n"
            "    st.session_state.peces += 1  # S'executa abans del rerun\n\n"
            "st.button(\"Revisar una peça\", on_click=revisar)\n"
            "st.write(\"Peces revisades:\", st.session_state.peces)"
        ),
    },
    {
        "claus": ["cache_data", "cache_resource", "cache", "memoria cau", "ttl", "lru_cache", "sha-256", "sha256", "hashable", "treballador_id"],
        "titol": "Memòria Cau a Streamlit (`cache_data` vs `cache_resource`) i a FastAPI (`lru_cache`)",
        "font": "`Streamlit (Python).pdf` (pàg. 39-45), `Desenvolupament Backend amb FastAPI.pdf` (pàg. 43-47), `Solucions Exercicis Streamlit.pdf` (Solucions 3, 4, 5, 7, 10) i `Exercicis FastAPI.pdf` ( Problemes 6 i 9)",
        "explicacio": (
            "**1. Diferència entre `@st.cache_data` i `@st.cache_resource` a Streamlit:**\n"
            "- **`@st.cache_data`**: S'utilitza per a funcions que retornen **dades serialitzables** (DataFrames de Pandas, llistes, diccionaris, textos, consultes a una API). A cada *Cache Hit* retorna una **còpia nova i independent**, de manera que si un usuari modifica la taula no altera les dades guardades per als altres.\n"
            "- **`@st.cache_resource`**: S'utilitza per a **objectes pesants o connexions** que no s'han de duplicar (models de Machine Learning o connexions a bases de dades). Aplica un patró **Singleton**: crea un únic objecte a la RAM i retorna sempre la **mateixa referència compartida** entre totes les sessions.\n"
            "- **Atenció al prefix guió baix (`_parametre`)**: Si un argument d'una funció amb cache comença per `_` (com `_treballador_id` al Problema 4), Streamlit **no l'inclou a la signatura (hash) de la cache**, provocant que tots els usuaris rebin el resultat del primer que hi va entrar.\n"
            "- **Paràmetre `ttl` (Time To Live)**: `ttl=300` **no** fa una consulta automàtica cada 5 minuts; només marca que la dada caduca als 5 minuts i es recalcularà quan algú la torni a demanar després d'haver caducat. Si buides la cache amb `funcio.clear()`, cal cridar `st.rerun()` per actualitzar la pantalla a l'acte.\n\n"
            "**2. Memòria Cau a FastAPI (`@lru_cache` i `fastapi-cache2`):**\n"
            "- `@lru_cache(maxsize=128)` guarda a la RAM del procés Python els resultats associats als arguments. Exigeix que tots els arguments siguin **hashables** (immutables). Per això no s'hi pot passar un objecte `UploadFile` o una llista; per fer cache d'una inferència d'IA sobre una imatge (Problema 9), es llegeixen els bytes, se'n calcula el hash hexadecimal **`SHA-256` (`str`)** i es passa aquest text a la funció amb `@lru_cache`."
        ),
        "codi": "",
    },
    {
        "claus": ["unity", "unitywebrequest", "corutina", "coroutine", "ienumerator", "yield", "startcoroutine", "awaitable", "jsonutility", "uploadhandlerraw", "downloadhandlerbuffer", "fil de treball", "backgroundthreadasync"],
        "titol": "Connexió entre Unity (C#) i FastAPI: Peticions HTTP, Corutines i `async/await`",
        "font": "`Connexio entre Unity i FastAPI.pdf` (pàg. 1-14)",
        "explicacio": (
            "**Com es comuniquen Unity i FastAPI?**\n"
            "Unity (C#) i FastAPI (Python) s'executen com a programes separats i **no** executen funcions l'un de l'altre directament; s'intercanvien missatges HTTP (`GET` per consultar, `POST` per enviar dades) en format **JSON**.\n\n"
            "**Elements clau a Unity:**\n"
            "1. **`UnityWebRequest`**: Prepara la petició HTTP i s'envia amb `SendWebRequest()`. Cada objecte `UnityWebRequest` només es pot enviar una vegada. En un `POST` amb JSON, es converteix l'objecte C# amb `JsonUtility.ToJson()`, es passa a bytes UTF-8 amb `UploadHandlerRaw`, es recull la resposta amb `DownloadHandlerBuffer` i s'afegeix la capçalera `Content-Type: application/json`.\n"
            "2. **Per què fem servir Corutines (`IEnumerator` + `yield return`) o `async / await` (`Awaitable` a Unity 6)?** Una resposta de xarxa no és immediata. Si esperéssim de forma síncrona al fil principal (o si cridéssim la petició dins d'`Update()` a cada fotograma), l'escena 3D es congelaria. Amb `yield return peticio.SendWebRequest()` o `await peticio.SendWebRequest()`, **només es pausa aquell mètode mentre el fil principal de Unity continua actualitzant l'escena**, sense necessitat de crear un fil de sistema operatiu nou.\n"
            "3. **Fil de treball (`Awaitable.BackgroundThreadAsync()`)**: Només s'utilitza quan Unity ha de fer un càlcul matemàtic intensiu de CPU (com recórrer milions de mesures); abans de tocar qualsevol objecte de l'escena cal tornar al fil principal amb `await Awaitable.MainThreadAsync()`.\n"
            "4. **Comprovació d'errors**: Abans de convertir el JSON amb `JsonUtility.FromJson<T>(peticio.downloadHandler.text)`, Unity sempre ha de comprovar `peticio.result == UnityWebRequest.Result.Success`, el `responseCode` (200, 404, 405, 422, 500) i `peticio.error`."
        ),
        "codi": "",
    },
    {
        "claus": ["async", "asincron", "asincrona", "sincron", "event loop", "time.sleep", "asyncio", "gather", "telemetria"],
        "titol": "Asincronia a FastAPI (`async def`, `await`, `asyncio.gather`) i bloqueig de l'Event Loop",
        "font": "`Desenvolupament Backend amb FastAPI.pdf` (pàg. 18-20) i `Exercicis FastAPI.pdf` (Problema 1)",
        "explicacio": (
            "**Diferència entre execució Síncrona i Asíncrona a FastAPI:**\n"
            "- **Model Síncron (Bloquejant)**: Si una funció fa servir `time.sleep(2.0)` (fins i tot si l'endpoint s'ha declarat amb `async def`, com passa al **Problema 1** d'Exercicis FastAPI), **`time.sleep()` congela completament l'Event Loop d'Uvicorn**. Si crides dos sensors de 2 segons cadascun, trigarà **4 segons** i durant aquest temps cap altre usuari podrà ser atès en cap ruta del servidor.\n"
            "- **Model Asíncron (No bloquejant)**: Quan una operació d'Entrada/Sortida (*I/O-bound*) utilitza `await` amb una funció asíncrona (com `await asyncio.sleep(2.0)`), la corrutina cedeix el control a l'Event Loop perquè el servidor atengui altres clients.\n"
            "- **Execució concurrent en 2 segons (`asyncio.gather`)**: Per executar les dues consultes de sensors alhora i reduir el temps total de 4 segons a **2 segons**, es declaren totes dues amb `async def` + `await asyncio.sleep(2.0)` i es llancen en paral·lel amb `await asyncio.gather(consultar_sensor_a(id), consultar_sensor_b(id))`."
        ),
        "codi": (
            "@app.get(\"/telemetria-optima/{id_sensor}\")\n"
            "async def obtenir_telemetria(id_sensor: int):\n"
            "    dada_a, dada_b = await asyncio.gather(\n"
            "        consultar_sensor_a_async(id_sensor),\n"
            "        consultar_sensor_b_async(id_sensor)\n"
            "    )\n"
            "    return {\"a\": dada_a, \"b\": dada_b}"
        ),
    },
    {
        "claus": ["uploadfile", "imatge", "imatges", "base64", "multipart", "pillow", "bytesio", "carregar-obra", "fitxer"],
        "titol": "Enviament i Processament d'Imatges Binàries (`multipart/form-data` i `UploadFile`)",
        "font": "`Desenvolupament Backend amb FastAPI.pdf` (pàg. 28-30), `Integracio de Streamlit amb FastAPI.pdf` (pàg. 8-11) i `Exercicis FastAPI.pdf` (Problema 2)",
        "explicacio": (
            "**1. Per què NO s'envien imatges dins d'un JSON en Base64? (Problema 2.1)**\n"
            "Una imatge digital és una matriu binària de bytes, no pas text. Codificar-la en **Base64** dins d'un JSON provoca una **penalització exacta de mida d'aproximadament un +33% (+33% a +37% amb metadades)** i consumeix molta CPU i memòria RAM tant al client (codificació) com al servidor (descodificació). Per això HTTP utilitza l'estàndard **`multipart/form-data`**.\n\n"
            "**2. Per què FastAPI utilitza la classe `UploadFile` en lloc de `bytes` purs? (Problema 2.2)**\n"
            "Si el servidor llegís totes les fotos entrants directament com a `bytes` a la RAM, desenes d'alumnes enviant fotos alhora esgotarien la memòria física (*Out of Memory*). `UploadFile` utilitza un **fitxer temporal híbrid (*SpooledTemporaryFile*)**: manté les dades a la memòria RAM només fins a un **llindar per defecte d'1 MB**. Si el fitxer supera 1 MB, bolca automàticament l'excedent a un fitxer temporal al disc dur.\n\n"
            "**3. Passos de processament amb Pillow (`io.BytesIO`):**\n"
            "Es valida que `image.content_type.startswith('image/')` (rebutjant amb HTTP 400 si no ho és), es llegeixen els bytes asíncronament amb `contents = await image.read()`, s'obre en memòria amb `Image.open(io.BytesIO(contents))` per extreure'n `amplada, alcada = img.size` i `img.format`, i es desa al disc amb `with open(..., 'wb')`."
        ),
        "codi": "",
    },
    {
        "claus": ["pydantic", "basemodel", "field", "422", "path parameter", "query parameter", "excel", "pandas", "openpyxl", "index=false", "to_dict"],
        "titol": "Validació amb Pydantic (`BaseModel`, `Field`), Paràmetres REST i Base de Dades Excel (`pandas`)",
        "font": "`Desenvolupament Backend amb FastAPI.pdf` (pàg. 6-8, 12-17, 21-27) i `Exercicis FastAPI.pdf` (Problemes 3 i 10)",
        "explicacio": (
            "**1. Dynamic Path Parameter vs Query Parameter (Problema 10.a/b):**\n"
            "- **Dynamic Path Parameter**: Variable obligatòria incrustada a la pròpia ruta entre claus (ex. `/cataleg/{nom_autor}`). Identifica de forma unívoca el recurs.\n"
            "- **Query Parameter**: Parells `clau=valor` opcionals que viatgen després del signe `?` separats per `&` (ex. `?any_minim=1880&limit=5`). Serveixen per filtrar o paginar. FastAPI distingeix tots dos automàticament comparant els noms dels arguments de la funció amb les variables `{}` de la ruta.\n\n"
            "**2. Validació amb Pydantic i Error HTTP 422 (Problema 3 i 10.c):**\n"
            "Les classes que hereten de `BaseModel` i utilitzen `Field(..., min_length=3, max_length=100, ge=0, le=2026)` validen les dades abans d'executar l'endpoint. Si algú envia `limit=cinc` on s'espera `int`, **Pydantic** intercepta la petició i retorna automàticament **HTTP 422 Unprocessable Entity** amb un JSON que indica a `loc` quin camp ha fallat.\n\n"
            "**3. Gestió d'`obres.xlsx` amb Pandas (`to_dict` i `index=False`, Problema 10.d/e):**\n"
            "- `df.to_dict(orient='records')` transforma el DataFrame en una **llista de diccionaris de Python** (`[{'id': 1, 'titol': '...'}, ...]`), estructura que FastAPI pot recórrer amb bucles `for` i serialitzar directament a JSON.\n"
            "- `df.to_excel(FITXER_EXCEL, index=False)`: El paràmetre `index=False` és imprescindible perquè Pandas no escrigui l'índex numèric de les files com una columna extra (`Unnamed: 0`). Si s'ometés durant 10 modificacions seguides, es crearien **10 columnes brossa addicionals** a l'Excel.\n"
            "- **Càlcul d'ID auto-incremental invariant**: Mai s'utilitza la posició de la fila com a ID perquè en esborrar una obra amb `DELETE` tots els índexs posteriors canviarien; es calcula sempre `max(llista_ids) + 1`."
        ),
        "codi": "",
    },
    {
        "claus": ["cors", "same-origin", "origen", "middleware", "corsmiddleware", "headers", "cookies", "httponly"],
        "titol": "Política del Mateix Origen (Same-Origin Policy), Middleware CORS, Headers i Cookies",
        "font": "`Desenvolupament Backend amb FastAPI.pdf` (pàg. 8-11, 31-33), `Connexio entre Unity i FastAPI.pdf` (pàg. 11) i `Exercicis FastAPI.pdf` (Problema 4)",
        "explicacio": (
            "**1. Què és la Política del Mateix Origen (*Same-Origin Policy*) i què defineix un origen? (Problema 4.1)**\n"
            "És una mesura de seguretat dels navegadors web que bloqueja per defecte les peticions HTTP fetes des d'un script cap a un origen diferent. Un **origen web** queda definit exactament per **tres paràmetres: Protocol (`http`/`https`), Domini/Host (`localhost`) i Port (`:8501` vs `:5000`)**.\n\n"
            "**2. Com funciona `CORSMiddleware` a FastAPI? (Problema 4.2/3/4)**\n"
            "Un *Middleware* és una duana global que intercepta totes les peticions abans d'entrar a la ruta i totes les respostes abans de sortir. Si el navegador fa una petició des de `http://localhost:8501` (Streamlit) cap a `http://localhost:5000` (FastAPI) i aquest origen no és a la llista `allow_origins`, el navegador bloqueja la resposta per error de CORS. (Nota: quan Unity s'executa com a aplicació d'escriptori o des de l'Editor, no és un navegador i no aplica CORS; només aplica si Unity s'exporta a WebGL/navegador).\n\n"
            "**3. Headers i Cookies:**\n"
            "Les **Headers** (`Header()`) transmeten metadades com `User-Agent` o `Authorization`. Les **Cookies** (`Cookie()`, creades amb `response.set_cookie(httponly=True, secure=True, samesite='strict')`) es guarden al navegador i s'adjunten automàticament per mantenir sessions protegides contra atacs XSS i CSRF."
        ),
        "codi": (
            "from fastapi.middleware.cors import CORSMiddleware\n\n"
            "app.add_middleware(\n"
            "    CORSMiddleware,\n"
            "    allow_origins=[\"http://localhost:8501\", \"http://127.0.0.1:8501\"],\n"
            "    allow_credentials=True,\n"
            "    allow_methods=[\"GET\", \"POST\"],\n"
            "    allow_headers=[\"*\"],\n"
            ")"
        ),
    },
    {
        "claus": ["oauth2", "jwt", "token", "stateless", "bcrypt", "passlib", "hs256", "signature", "payload", "renovar-token", "caducat"],
        "titol": "Autenticació i Seguretat: OAuth2, Tokens JWT (Stateless) i Hashing amb Bcrypt",
        "font": "`Desenvolupament Backend amb FastAPI.pdf` (pàg. 34-40) i `Exercicis FastAPI.pdf` (Problemes 5 i 8)",
        "explicacio": (
            "**1. Diferència entre OAuth2 i JWT (Problema 5.1):**\n"
            "- **OAuth2**: És l'estàndard/protocol que defineix el flux d'autorització (l'usuari envia credencials una sola vegada a `POST /token` amb `OAuth2PasswordRequestForm` i després envia el token a la capçalera `Authorization: Bearer <token>`).\n"
            "- **JWT (JSON Web Token)**: És el format criptogràfic del token en si mateix.\n\n"
            "**2. Per què és *Stateless* (sense estat) i quines són les 3 parts d'un JWT? (Problema 5.2/3):**\n"
            "Un JWT s'estructura en **`Header.Payload.Signature`** separats per punts:\n"
            "- **Header**: Algorisme (`HS256`) i tipus (`JWT`), codificat en Base64Url.\n"
            "- **Payload**: Dades de l'usuari (`sub`: identitat, `exp`: data de caducitat). **Està codificat en Base64Url, NO encriptat**: qualsevol el pot llegir a `jwt.io`, per això és un error greu de seguretat posar-hi la contrasenya.\n"
            "- **Signature**: Es calcula amb `HMAC-SHA256(Base64(Header) + '.' + Base64(Payload), SECRET_KEY)`. Fa que el sistema sigui **Stateless** perquè el servidor no guarda sessions en RAM ni consulta la base de dades a cada petició: li basta recalcular la signatura amb la seva `SECRET_KEY`.\n\n"
            "**3. Què passa si el token caduca o un atacant modifica `sub` de 'alumne' a 'professor'? (Problema 8):**\n"
            "- Si han passat 35 minuts i el límit és 30 (`exp`), `jwt.decode()` llança `ExpiredSignatureError` (`PyJWTError`) i el servidor retorna **HTTP 401 Unauthorized**.\n"
            "- Si un atacant modifica el Payload sense conèixer la `SECRET_KEY`, el resum matemàtic HMAC-SHA256 recalculat pel servidor no coincidirà amb la signatura del paquet i serà rebutjat a l'instant.\n"
            "- Les contrasenyes a la base de dades es guarden sempre amb **hash irreversible Bcrypt** (`CryptContext(schemes=['bcrypt'])`)."
        ),
        "codi": "",
    },
    {
        "claus": ["depends", "injeccio", "dependencia", "dependencies", "dependency injection"],
        "titol": "Injecció de Dependències a FastAPI (`Depends`)",
        "font": "`Desenvolupament Backend amb FastAPI.pdf` (pàg. 40-42) i `Exercicis FastAPI.pdf` (Problema 7)",
        "explicacio": (
            "**Què és el patró d'Injecció de Dependències (`Depends`) i quins problemes resol? (Problema 7)**\n"
            "Si carreguem el fitxer `obres.xlsx` o validem el token manualment dins de cada funció endpoint, provoquem **duplicació massiva de codi, alt acoblament i dificultat de manteniment**. Amb `parametre = Depends(funcio_auxiliar)`, l'endpoint només declara què necessita i FastAPI executa un cicle de **4 fases** abans d'entrar a la ruta:\n"
            "1. **Detecció i resolució prèvia**: Intercepta la crida i executa la funció de dependència.\n"
            "2. **Extracció i transformació**: Llegeix capçaleres, tokens o l'arxiu Excel.\n"
            "3. **Injecció directa a l'argument**: Lliura la dada ja validada a l'endpoint.\n"
            "4. **Barrera de seguretat**: Si la dependència detecta un error (token invàlid o obra inexistent) i llança `raise HTTPException(401/404)`, FastAPI talla la petició immediatament sense arribar a executar el codi de l'endpoint. A més, les dependències es poden encadenar (una dependència pot rebre al seu torn un altre `Depends()`)."
        ),
        "codi": "",
    },
    {
        "claus": ["apirouter", "router", "modular", "include_router", "lifespan", "asynccontextmanager"],
        "titol": "Modularització amb `APIRouter` i Cicle de Vida (`lifespan`)",
        "font": "`Desenvolupament Backend amb FastAPI.pdf` (pàg. 46-50)",
        "explicacio": (
            "**1. `APIRouter` (Capítol 8):**\n"
            "Quan un projecte creix, tenir tots els endpoints en un sol `main.py` és inmanejable. `APIRouter(prefix='/obres', tags=['Catàleg d\\'Art'])` funciona com una mini-aplicació FastAPI en un fitxer separat (`routers/obres.py`) que després es connecta al fitxer principal amb `app.include_router(router_obres)`. Això desacopla el codi, evita repetir el prefix `/obres` i agrupa els endpoints a Swagger UI (`/docs`).\n\n"
            "**2. Cicle de vida amb `lifespan` i `yield` (Capítol 7):**\n"
            "Amb `@asynccontextmanager` i `async def lifespan(app: FastAPI):`, la paraula clau `yield` divideix el servidor en tres etapes: **abans del `yield`** (fase d'arrencada: carregar models d'IA a la RAM o inicialitzar `FastAPICache`), **durant el `yield`** (el servidor escolta i atén peticions), i **després del `yield`** (fase de tancament: alliberar recursos i tancar connexions de forma segura)."
        ),
        "codi": "",
    },
    {
        "claus": ["groq", "ollama", "openai", "historial", "xat", "chat_input", "chat_message", "write_stream", "conversa"],
        "titol": "Construcció de Xatbots amb Streamlit, Memòria de Conversa i IA Gratuïta (Groq / Ollama)",
        "font": "`Streamlit (Python).pdf` (pàg. 49-61), `Integracio de Streamlit amb FastAPI.pdf` (pàg. 12-16) i `Solucions Exercicis Streamlit.pdf` (Solució 9)",
        "explicacio": (
            "**Com funciona un xat amb IA a Streamlit segons els apunts?**\n"
            "1. **Components visuals**: `st.chat_input()` captura la pregunta al peu de la pàgina i `with st.chat_message(role):` dibuixa les bafarades d'`user` i `assistant`.\n"
            "2. **Per què el model no té memòria per si sol? (Problema 9 de Streamlit)**: Els models d'IA són *stateless*; només reben el que els envies a la llista `messages` d'aquella crida. Posar `@st.cache_data` **no** li dóna memòria conversacional. Cal guardar la llista de missatges a `st.session_state.historial` i enviar l'historial (o els últims missatges + un resum per no superar el límit de tokens) en cada consulta.\n"
            "3. **Alternatives 100% gratuïtes a OpenAI explicades a les pàgines 52-55 dels apunts**:\n"
            "   - **Groq Cloud**: Utilitza la mateixa llibreria `OpenAI` canviant `base_url='https://api.groq.com/openai/v1'` i guardant `GROQ_API_KEY` de forma privada a `.streamlit/secrets.toml`.\n"
            "   - **Ollama Local**: Executa models com `llama3.2` directament a la RAM i CPU del teu propi ordinador (`base_url='http://localhost:11434/v1'`, `api_key='ollama'`) sense enviar cap dada a Internet i sense cap cost."
        ),
        "codi": "",
    },
]


# Solucionari integrat dels problemes d'Exercicis Streamlit i Exercicis FastAPI
SOLUCIONARI_PROBLEMES = {
    ("streamlit", 1): (
        "**Resolució del Problema 1 d'Streamlit (`Exercicis Streamlit.pdf` i `Solucions Exercicis Streamlit.pdf`, pàg. 1):**\n"
        "- **Per què s'equivoquen tant la Júlia com en Pol?** La Júlia confon la reexecució del fitxer `.py` amb reiniciar el procés del servidor: quan mous un filtre el programa sí que es torna a executar de dalt a baix i les **variables normals** (com `total = 0`) es tornen a assignar, però **no** s'esborra ni `st.session_state` ni la memòria cau. En Pol confon reutilitzar un objecte en memòria cau amb evitar la reexecució del programa: el fitxer sí que es torna a executar, però en arribar a `model = carregar_model()`, `@st.cache_resource` retorna la instància ja guardada sense executar el cos de la funció."
    ),
    ("streamlit", 2): (
        "**Resolució del Problema 2 d'Streamlit (`Solucions Exercicis Streamlit.pdf`, pàg. 2):**\n"
        "- **Taula de resultats després de 2 clics**:\n"
        "  - **Versió A** (variable normal `peces = 0`): Primer clic mostra `1`, segon clic mostra `1`, valor final guardat: `1` (però es reinicialitzarà a 0 al següent rerun).\n"
        "  - **Versió B** (`st.write` abans del botó amb `session_state`): Primer clic mostra `0`, segon clic mostra `1`, valor guardat al final a `session_state.peces`: `2`. L'error és que mostra el valor *abans* de sumar-hi el clic actual.\n"
        "  - **Versió C** (amb callback `on_click=revisar`): Primer clic mostra `1`, segon clic mostra `2`, valor guardat al final: `2`. Funciona bé perquè el callback s'executa *abans* de reexecutar el cos principal."
    ),
    ("streamlit", 3): (
        "**Resolució del Problema 3 d'Streamlit (`Solucions Exercicis Streamlit.pdf`, pàg. 2-3):**\n"
        "- **1a afirmació incorrecta**: `ttl=300` no executa cap consulta sola cada 5 minuts; només indica que el resultat guardat caduca als 5 minuts quan algú el torni a demanar.\n"
        "- **2a afirmació incorrecta**: Prémer el botó i fer `consultar_preus.clear()` no canvia el dataframe que ja s'ha dibuixat a la pantalla durant aquella execució, perquè `preus = consultar_preus()` i `st.dataframe(preus)` s'han executat *abans* del bloc `if st.button(...)`.\n"
        "- **Correcció**: Afegir `st.rerun()` just després de `consultar_preus.clear()` (o fer servir un callback `on_click`), i per a refresc periòdic usar `@st.fragment(run_every=...)`."
    ),
    ("streamlit", 4): (
        "**Resolució del Problema 4 d'Streamlit (`Solucions Exercicis Streamlit.pdf`, pàg. 3):**\n"
        "- **Causa del problema**: El paràmetre `_treballador_id` comença per un guió baix (`_`). A Streamlit, qualsevol argument amb prefix `_` **no participa en la clau de la memòria cau**, de manera que tots els treballadors comparteixen la mateixa entrada de cache del primer usuari.\n"
        "- **Solució correcta**: L'opció **2** (treure el guió baix: `def obtenir_nomina(treballador_id):` mantenint l'autenticació verificada). Rebre una còpia nova amb `cache_data` evita mutar l'original, però no garanteix que l'original escollit pertanyi a l'usuari correcte si la clau de cache ignora l'ID."
    ),
    ("streamlit", 5): (
        "**Resolució del Problema 5 d'Streamlit (`Solucions Exercicis Streamlit.pdf`, pàg. 4):**\n"
        "- **Model de classificació pesat**: `@st.cache_resource` (instància única compartida en RAM).\n"
        "- **Filtres, últim resultat i historial de xat de cada estudiant**: `st.session_state` (estat privat de cada sessió).\n"
        "- **Taula pública que s'actualitza cada hora i càlcul lent segons paràmetres**: `@st.cache_data(ttl=3600)` i `@st.cache_data`.\n"
        "- **Conversió senzilla de Celsius a Kelvin**: Variable normal o funció sense cache.\n"
        "- **Connexió a base de dades**: `@st.cache_resource` (comprovant que sigui *thread-safe* per a accés simultani)."
    ),
    ("streamlit", 6): (
        "**Resolució del Problema 6 d'Streamlit (`Solucions Exercicis Streamlit.pdf`, pàg. 4-5):**\n"
        "1. **Obrir l'aplicació** (Execució completa): `general = 1`, `local = 1`, `resultat = None`.\n"
        "2. **Canviar 2 per 7 al formulari sense enviar** (Cap execució Python): `general = 1`, `local = 1`, `resultat = None`.\n"
        "3. **Prémer 'Acció local'** (Només s'executa el `@st.fragment panell()`): `general = 1`, `local = 2`, `resultat = None`.\n"
        "4. **Prémer 'Aplicar' al formulari** (Execució completa amb valor 7): `general = 2`, `local = 3`, `resultat = 70`.\n"
        "5. **Prémer 'Acció general'** (Execució completa): `general = 3`, `local = 4`, `resultat = 70` (continua visible perquè `st.write(st.session_state.resultat)` és fora de l'`if enviat:`)."
    ),
    ("fastapi", 1): (
        "**Resolució del Problema 1 de FastAPI (`Exercicis FastAPI.pdf`, pàg. 1):**\n"
        "- Tot i declarar `async def`, les funcions `consultar_sensor_a` i `consultar_sensor_b` fan servir `time.sleep(2.0)`, que és **síncron i bloquejant**. Això congela l'Event Loop d'Uvicorn durant 2 + 2 = **4 segons** i impedeix atendre cap altre client.\n"
        "- **Solució (`/telemetria-optima/{id_sensor}`)**: Declarar els sensors com `async def` utilitzant `await asyncio.sleep(2.0)` i executar-los concurrentment amb `dada_a, dada_b = await asyncio.gather(consultar_sensor_a(id_sensor), consultar_sensor_b(id_sensor))`, reduint el temps total a **2 segons**."
    ),
    ("fastapi", 2): (
        "**Resolució del Problema 2 de FastAPI (`Exercicis FastAPI.pdf`, pàg. 1-2):**\n"
        "- Enviar una foto en Base64 dins d'un JSON incrementa la mida un **~33%** i penalitza la CPU. FastAPI utilitza `UploadFile` sobre `multipart/form-data` amb un fitxer temporal híbrid que manté els bytes a la RAM fins a un llindar d'**1 MB** i bolca la resta al disc per evitar un *Out of Memory*.\n"
        "- L'endpoint `POST /carregar-obra` valida `image.content_type.startswith('image/')` (o llança HTTP 400), llegeix `contents = await image.read()`, obre la imatge amb `Image.open(io.BytesIO(contents))` per obtenir `amplada, alcada = img.size` i `img.format`, la desa a `captures/` amb `open(..., 'wb')` i retorna les metadades amb codi 200 OK."
    ),
}


def cercar_explicacio_estructurada(pregunta):
    """Analitza la pregunta i retorna explicacions pedagògiques i resolucions de problemes si coincideixen."""
    q_norm = normalizar(pregunta)
    respostes = []

    # 1. Comprovar si pregunta per un problema concret dels exercicis (ex. "problema 1", "exercici 4")
    m_prob = re.search(r"\b(problema|exercici|solucio)\s*(\d+)\b", q_norm)
    if m_prob:
        num = int(m_prob.group(2))
        es_fastapi = any(k in q_norm for k in ("fastapi", "uvicorn", "sensor", "obra", "jwt", "cors", "uploadfile"))
        es_streamlit = any(k in q_norm for k in ("streamlit", "julia", "pol", "peces", "nomina", "fragment", "cache_resource"))
        if es_fastapi and ("fastapi", num) in SOLUCIONARI_PROBLEMES:
            respostes.append((
                f"Resolució del Problema {num} de FastAPI",
                "`Exercicis FastAPI.pdf` i `Solucions Exercicis FastAPI.pdf`",
                SOLUCIONARI_PROBLEMES[("fastapi", num)],
                "",
            ))
        elif es_streamlit and ("streamlit", num) in SOLUCIONARI_PROBLEMES:
            respostes.append((
                f"Resolució del Problema {num} d'Streamlit",
                "`Exercicis Streamlit.pdf` i `Solucions Exercicis Streamlit.pdf`",
                SOLUCIONARI_PROBLEMES[("streamlit", num)],
                "",
            ))
        else:
            for (mod, n), txt in SOLUCIONARI_PROBLEMES.items():
                if n == num:
                    respostes.append((
                        f"Resolució del Problema {num} ({mod.capitalize()})",
                        f"`Exercicis {mod.capitalize()}.pdf`",
                        txt,
                        "",
                    ))

    # 2. Puntuar els temes de la base explicativa segons els termes de la consulta
    terminos = extraer_terminos_consulta(pregunta)
    puntuats = []
    for item in BASE_EXPLICATIVA_COMPLETA:
        pts = 0
        for clau in item["claus"]:
            clau_n = normalizar(clau)
            if clau_n in q_norm:
                pts += 4
            elif any(t == clau_n or (len(t) >= 4 and t in clau_n) for t in terminos):
                pts += 2
        if pts > 0:
            puntuats.append((pts, item))

    puntuats.sort(key=lambda x: x[0], reverse=True)
    for _, item in puntuats[:2]:
        respostes.append((item["titol"], item["font"], item["explicacio"], item["codi"]))

    return respostes


def sintetitzar_fragments_pdf(pregunta, fragmentos):
    """Construeix una explicació redactada i coherent a partir de les frases més rellevants dels PDFs."""
    terminos = extraer_terminos_consulta(pregunta)
    frases_seleccionades = []

    for f in fragmentos:
        # Dividir el text de la pàgina en paràgrafs/frases llegibles
        blocs = re.split(r"(?<=[\.\:\?])\s+", f["texto"])
        millors_blocs = []
        for b in blocs:
            b_net = re.sub(r"\s+", " ", b).strip()
            if len(b_net) < 35:
                continue
            b_norm = normalizar(b_net)
            hits = sum(1 for t in terminos if t in b_norm)
            if hits > 0:
                millors_blocs.append((hits, b_net))
        millors_blocs.sort(key=lambda x: x[0], reverse=True)
        if millors_blocs:
            resum_pag = " ".join(b for _, b in millors_blocs[:3])
            frases_seleccionades.append((f["fichero"], f["seccion"], f["pagina"], resum_pag))

    return frases_seleccionades


def generar_resposta_completa(pregunta, proveedor, api_key, modelo):
    """
    1) Cerca el concepte o problema als 8 PDFs de la web.
    2) Si es troba als documents: genera una explicació pedagògica completa que resol el dubte,
       especificant exactament en quin fitxer i pàgina es troba.
    3) Si NO es troba als documents: cerca a Internet i avisa explícitament que la informació
       no estava als documents de la web i s'ha cercat a Internet.
    """
    fragmentos = buscar_contexto_relevante(pregunta, top_k=4)
    explicacions_base = cercar_explicacio_estructurada(pregunta)

    # CAS 1: El tema o problema ES TROBA als documents de la web
    if explicacions_base or fragmentos:
        fonts_llista = []
        for _, font_txt, _, _ in explicacions_base:
            if font_txt not in fonts_llista:
                fonts_llista.append(font_txt)
        for f in fragmentos:
            ref = f"`{f['fichero']}` ({f['seccion']}, pàg. {f['pagina']})"
            if ref not in fonts_llista:
                fonts_llista.append(ref)

        capcalera = (
            "**FONT VERIFICADA: DOCUMENTACIÓ DE L'ASSIGNATURA**\n\n"
            f"Aquesta explicació s'ha elaborat a partir dels documents de la web: {', '.join(fonts_llista[:4])}."
        )

        # Si hi ha un model LLM actiu (Groq / Ollama / Gemini), redacta una resposta a mida combinant la base i els PDFs
        if not proveedor.startswith("Motor Pedagògic") and (api_key or proveedor.startswith("Ollama")):
            context_pdf = "\n\n".join(
                [f"[{f['fichero']} - Pàgina {f['pagina']}]:\n{f['texto']}" for f in fragmentos]
            )
            context_base = "\n\n".join(
                [f"{tit} ({fnt}):\n{exp}" for tit, fnt, exp, _ in explicacions_base]
            )
            prompt_sys = (
                "Ets el professor assistent de l'assignatura Realitat Augmentada amb Intel·ligència Artificial. "
                "Respon sempre en català, sense utilitzar cap emoji. "
                "Explica el concepte o resol el dubte de manera molt clara, didàctica i completa (no et limitis a dir on apareix la paraula). "
                "Cita explícitament el nom del fitxer PDF i la pàgina d'on prové la informació.\n\n"
                f"SÍNTESI DEL TEMARI:\n{context_base}\n\nFRAGMENTS DELS PDFS:\n{context_pdf}"
            )
            try:
                text_llm = consultar_ia_gratis(
                    proveedor,
                    api_key,
                    modelo,
                    [{"role": "system", "content": prompt_sys}, {"role": "user", "content": pregunta}],
                )
                return f"{capcalera}\n\n{text_llm}", fragmentos
            except Exception:
                pass

        # Motor Pedagògic Integrat (funciona sense API Key i explica el concepte a fons)
        blocs_resposta = [capcalera]

        for titol, font, explicacio, codi in explicacions_base:
            blocs_resposta.append(f"### {titol}\n*Referència principal: {font}*\n\n{explicacio}")
            if codi:
                blocs_resposta.append(f"```python\n{codi}\n```")

        sintesi_pags = sintetitzar_fragments_pdf(pregunta, fragmentos)
        if sintesi_pags:
            if not explicacions_base:
                blocs_resposta.append("### Explicació extreta dels apunts i exercicis")
                for fitxer, seccio, pag, text_sint in sintesi_pags:
                    blocs_resposta.append(
                        f"**Segons `{fitxer}` ({seccio}, pàgina {pag}):**\n\n{text_sint}"
                    )

        return "\n\n".join(blocs_resposta), fragmentos

    # CAS 2: El concepte NO és als documents de la web -> Cerca automàtica a Internet
    avis_internet = (
        "**AVÍS: INFORMACIÓ NO TROBADA ALS DOCUMENTS DE LA WEB — CERCA A INTERNET**\n\n"
        "S'han revisat tots els fitxers PDF d'apunts i exercicis pujats a la plataforma i **aquest concepte "
        "no figura als documents de l'assignatura**. Tot seguit s'explica el concepte a partir de la cerca "
        "realitzada a Internet:"
    )

    resultats_web = buscar_en_internet(pregunta)
    blocs_web = [avis_internet]

    if not proveedor.startswith("Motor Pedagògic") and (api_key or proveedor.startswith("Ollama")):
        context_w = "\n\n".join([f"{r['titulo']} ({r['url']}): {r['extracto']}" for r in resultats_web])
        prompt_w = (
            "Respon en català i sense cap emoji. Indica clarament que aquesta informació no apareix als documents "
            "de la web i que s'ha cercat a Internet, i tot seguit explica el concepte de manera clara i pedagògica:\n\n"
            f"{context_w}"
        )
        try:
            resp_w = consultar_ia_gratis(
                proveedor,
                api_key,
                modelo,
                [{"role": "system", "content": prompt_w}, {"role": "user", "content": pregunta}],
            )
            blocs_web.append(resp_w)
            return "\n\n".join(blocs_web), []
        except Exception:
            pass

    if resultats_web:
        for idx, r in enumerate(resultats_web, 1):
            blocs_web.append(
                f"### {idx}. {r['titulo']}\n"
                f"*Font externa consultada: [{r['fuente']}]({r['url']})*\n\n"
                f"{r['extracto']}"
            )
    else:
        blocs_web.append(
            "No s'ha trobat cap definició verificada a les fonts externes per a aquesta consulta. "
            "Prova d'escriure el nom tècnic del concepte que vols consultar."
        )

    return "\n\n".join(blocs_web), []


# Configuració de privadesa i motors gratuïts
with st.expander("Opcions del Motor d'IA Gratuït i Privadesa (Sense exposar cap clau pública)"):
    st.markdown(
        "**Com aconseguir la màxima potència 100% gratis i sense posar res públic a Internet?**\n"
        "1. **Motor Pedagògic Integrat + Internet (Per defecte)**: No necessita cap clau API. Explica tots els conceptes i resol els problemes dels 8 PDFs, i si preguntes alguna cosa externa la cerca a la Viquipèdia/DuckDuckGo.\n"
        "2. **Groq Cloud (100% Gratis, explicat a la pàg. 52 dels teus apunts `Streamlit (Python).pdf`)**: Pots crear una clau gratuïta a `console.groq.com` i desar-la al teu fitxer local `.streamlit/secrets.toml` (`GROQ_API_KEY = \"...\"`). Aquest fitxer està blocat a `.gitignore`, de manera que **mai es puja a GitHub ni és públic**.\n"
        "3. **Ollama Local (100% Gratis i 100% Privat al teu PC, pàg. 53-54 dels apunts)**: Executa `ollama run llama3.2` al teu ordinador; res no surt a Internet."
    )
    c1, c2, c3 = st.columns([2.2, 1.8, 2])
    proveedor = c1.selectbox(
        "Motor de resposta",
        [
            "Motor Pedagògic Integrat + Internet (Sense clau API)",
            "Groq Cloud (Llama 3.3 70B - Gratis amb secrets.toml)",
            "Ollama Local (http://localhost:11434 - 100% Privat)",
            "Google Gemini (Gemini 2.5 Flash - Gratis)",
        ],
    )
    if proveedor.startswith("Groq"):
        modelos = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]
        def_key = secret_groq
    elif proveedor.startswith("Ollama"):
        modelos = ["llama3.2", "qwen2.5"]
        def_key = "ollama"
    elif proveedor.startswith("Google"):
        modelos = ["gemini-2.5-flash", "gemini-2.0-flash"]
        def_key = secret_gemini
    else:
        modelos = ["Síntesi Pedagògica + Cerca Documental i Web"]
        def_key = ""

    modelo = c2.selectbox("Model", modelos)
    api_key = c3.text_input("Clau privada (llegida de secrets.toml si existeix)", value=def_key, type="password")

# Botons interactius de consulta ràpida
st.markdown("**Consultes d'exemple per comprovar l'explicació de conceptes i resolució de problemes:**")
b1, b2, b3, b4 = st.columns(4)
sugerencia = None
if b1.button("Què és FastAPI i per què s'utilitza?", use_container_width=True):
    sugerencia = "Què és FastAPI, quins avantatges té i com es connecta amb Unity i Streamlit?"
if b2.button("Explica cache_data vs cache_resource", use_container_width=True):
    sugerencia = "Explica la diferència entre st.cache_data, st.cache_resource i st.session_state."
if b3.button("Resol el Problema 1 de FastAPI (async)", use_container_width=True):
    sugerencia = "Resol el Problema 1 de FastAPI sobre async def, time.sleep i l'Event Loop d'Uvicorn."
if b4.button("Com funcionen les Corutines a Unity?", use_container_width=True):
    sugerencia = "Com funciona la comunicació HTTP a Unity amb UnityWebRequest, corutines i yield return?"

if "historial_xat_ca" not in st.session_state:
    st.session_state["historial_xat_ca"] = [
        {
            "role": "assistant",
            "content": (
                "Benvingut a l'Assistent de **Realitat Augmentada amb Intel·ligència Artificial**. "
                "Pots preguntar qualsevol concepte teòric (`FastAPI`, `Streamlit`, `UnityWebRequest`, `Corutines`, "
                "`Pydantic`, `UploadFile`, `OAuth2 i JWT`, `CORS`, `Depends`, `cache_data`) o demanar la resolució "
                "de qualsevol problema dels exercicis (ex. *«Resol el Problema 2 d'Streamlit»* o *«Resol el Problema 1 de FastAPI»*)."
            ),
        }
    ]

col_top1, col_top2, col_top3 = st.columns([3.2, 1.4, 1.4])
if col_top3.button("Reiniciar conversa", use_container_width=True):
    st.session_state["historial_xat_ca"] = st.session_state["historial_xat_ca"][:1]
    st.rerun()

export_json = json.dumps(
    {"versio": 1, "data": datetime.now().isoformat(), "missatges": st.session_state["historial_xat_ca"]},
    ensure_ascii=False,
    indent=2,
)
col_top2.download_button(
    "Desar conversa (.json)",
    data=export_json.encode("utf-8"),
    file_name=f"conversa_raia_{uuid4().hex[:6]}.json",
    mime="application/json",
    use_container_width=True,
)

for msg in st.session_state["historial_xat_ca"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("fragments"):
            with st.expander("Veure passatges originals verificats als fitxers PDF"):
                for f in msg["fragments"]:
                    st.markdown(
                        f"**Fitxer: `{f['fichero']}` ({f['seccion']}, pàgina {f['pagina']})**\n\n"
                        f"> {f['texto'][:500]}..."
                    )

pregunta_usuari = st.chat_input("Escriu el teu dubte sobre apunts, exercicis o qualsevol concepte...")
pregunta_final = sugerencia or pregunta_usuari

if pregunta_final:
    st.session_state["historial_xat_ca"].append({"role": "user", "content": pregunta_final})
    with st.chat_message("user"):
        st.markdown(pregunta_final)

    with st.chat_message("assistant"):
        with st.spinner("Elaborant l'explicació i verificant els documents..."):
            resposta_txt, frags = generar_resposta_completa(
                pregunta_final, proveedor, api_key, modelo
            )
            st.markdown(resposta_txt)
            if frags:
                with st.expander("Veure passatges originals verificats als fitxers PDF"):
                    for f in frags:
                        st.markdown(
                            f"**Fitxer: `{f['fichero']}` ({f['seccion']}, pàgina {f['pagina']})**\n\n"
                            f"> {f['texto'][:500]}..."
                        )

    st.session_state["historial_xat_ca"].append(
        {"role": "assistant", "content": resposta_txt, "fragments": frags}
    )
