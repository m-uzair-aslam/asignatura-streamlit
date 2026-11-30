import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

import streamlit as st

from config import ASIGNATURA
from utils import (
    buscar_contexto_relevante,
    buscar_en_internet,
    cabecera_universitaria,
    consultar_ia_gratis,
    escanear,
    obtener_fragmentos_corpus,
)

cabecera_universitaria(
    kicker="SISTEMA DE CONSULTA DOCUMENTAL I VERIFICACIÓ EXTERNA",
    titulo="Asistente Documental de la Asignatura",
    subtitulo=(
        "Este asistente consulta en primer lugar todos los documentos PDF subidos a la plataforma "
        "(apuntes y ejercicios). Si localiza la información, explica el concepto indicando el fichero exacto y la página. "
        "Si la consulta no figura en los documentos de la asignatura, realiza automáticamente una búsqueda en Internet "
        "y advierte de forma explícita que la respuesta proviene de fuentes externas."
    ),
    meta=f'{ASIGNATURA["universidad"]} · {ASIGNATURA["arquitectura"]}',
)

# Detectar claves configuradas en secrets.toml (como se explica en el tema 8 de los apuntes de Streamlit)
secret_groq = ""
secret_gemini = ""
try:
    secret_groq = str(st.secrets.get("GROQ_API_KEY", ""))
    secret_gemini = str(st.secrets.get("GEMINI_API_KEY", ""))
except Exception:
    pass

with st.expander("Configuración opcional del modelo generativo (Groq / Ollama / Gemini) y gestión de conversación"):
    st.markdown(
        "El buscador documental y la consulta automática en Internet funcionan de manera autónoma y gratuita sin clave. "
        "Si además deseas redacción generativa mediante un LLM (según el apartado 8 de los apuntes de Streamlit), "
        "puedes activar **Groq** (`GROQ_API_KEY`), **Ollama local** (`localhost:11434`) o **Gemini**."
    )
    c1, c2, c3 = st.columns([2, 2, 2])
    proveedor = c1.selectbox(
        "Motor de síntesis",
        [
            "Motor Documental Directo + Internet (Sin clave API)",
            "Groq Cloud (Compatible con OpenAI API - Gratis)",
            "Ollama Local (http://localhost:11434)",
            "Google Gemini API (Gratis)",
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
        modelos = ["Extracción estructurada + Wikipedia/DuckDuckGo API"]
        def_key = ""

    modelo = c2.selectbox("Modelo", modelos)
    api_key = c3.text_input("Clave API (opcional si está en secrets.toml)", value=def_key, type="password")


# Base de síntesis académica exacta extraída de los 8 PDFs de la asignatura
SINTESIS_APUNTES = {
    "session_state": (
        "**Explicación según los apuntes (`Streamlit (Python).pdf` y `Solucions Exercicis Streamlit.pdf`)**:\n"
        "En Streamlit, cada interacción del usuario reejecuta el script de Python de arriba abajo. Las variables normales "
        "vuelven a inicializarse en cada ejecución, pero `st.session_state` conserva los valores dentro de la misma sesión "
        "(pestaña abierta del navegador). No es un almacenamiento permanente: si se recarga la página en el navegador o se abre "
        "otra pestaña, se crea una sesión nueva e independiente."
    ),
    "cache": (
        "**Explicación según los apuntes (`Streamlit (Python).pdf` cap. 6 y `Desenvolupament Backend amb FastAPI.pdf` cap. 7)**:\n"
        "- **`@st.cache_data`**: Guarda en memoria RAM resultados de funciones que devuelven datos serializables (DataFrames, listas, textos, llamadas a API). "
        "En cada *Cache Hit* devuelve una **copia nueva e independiente**, evitando que un usuario corrompa los datos globales.\n"
        "- **`@st.cache_resource`**: Diseñado para objetos pesados no serializables que no deben duplicarse (modelos de Machine Learning o conexiones a bases de datos). "
        "Sigue un patrón *Singleton*: devuelve una **única instancia compartida** entre todas las sesiones y reruns.\n"
        "- **Caching en FastAPI (`@lru_cache` y `fastapi-cache2`)**: En el backend reduce el acceso repetido a disco (ej. `obres.xlsx`) o la inferencia repetida de redes neuronales (usando el hash SHA-256 de la imagen como clave hashable)."
    ),
    "unity": (
        "**Explicación según los apuntes (`Connexio entre Unity i FastAPI.pdf`)**:\n"
        "Unity (C#) y FastAPI (Python) se ejecutan como procesos independientes y se comunican mediante peticiones HTTP (`GET` y `POST`) intercambiando JSON. "
        "Unity utiliza la clase **`UnityWebRequest`** (`UnityWebRequest.Get()` o `POST` con `UploadHandlerRaw` y `DownloadHandlerBuffer`). "
        "Para no bloquear el hilo principal que actualiza los fotogramas de la escena mientras espera la red, Unity emplea **corutinas** "
        "(`IEnumerator`, `StartCoroutine()` y `yield return peticio.SendWebRequest()`) o bien **`async / await`** con `Awaitable` en Unity 6. "
        "Para serializar objetos C# se emplea `JsonUtility.ToJson()` y `JsonUtility.FromJson<T>()`."
    ),
    "cors": (
        "**Explicación según los apuntes (`Desenvolupament Backend amb FastAPI.pdf` cap. 6.1 y `Connexio entre Unity i FastAPI.pdf` cap. 5.1)**:\n"
        "Los navegadores aplican la política del mismo origen (*Same-Origin Policy*), donde un origen se define por tres parámetros: "
        "**protocolo, host (dominio) y puerto**. Cuando un frontend en navegador (como Streamlit o Unity WebGL) realiza peticiones a un origen distinto, "
        "**`CORSMiddleware`** en FastAPI actúa como aduana verificando `allow_origins`, `allow_credentials`, `allow_methods` y `allow_headers`."
    ),
    "jwt": (
        "**Explicación según los apuntes (`Desenvolupament Backend amb FastAPI.pdf` cap. 6.3 y `Exercicis FastAPI.pdf` prob. 5 y 8)**:\n"
        "**OAuth2** es el protocolo que gestiona la autorización (mediante el endpoint `POST /token` con `OAuth2PasswordRequestForm`), "
        "mientras que **JWT (JSON Web Token)** es el formato de token autónomo y sin estado (*stateless*). "
        "Un JWT consta de tres partes separadas por puntos (`Header.Payload.Signature`). El Header y el Payload viajan codificados en Base64Url "
        "(no encriptados, por lo que nunca debe incluirse la contraseña en el Payload), y la firma se calcula con `HMAC-SHA256` y la `SECRET_KEY` del servidor. "
        "Las contraseñas en base de datos se almacenan siempre con hash **Bcrypt** (`passlib`)."
    ),
    "async": (
        "**Explicación según los apuntes (`Desenvolupament Backend amb FastAPI.pdf` cap. 3 y `Exercicis FastAPI.pdf` prob. 1)**:\n"
        "FastAPI opera de forma asíncrona sobre ASGI (Starlette + Uvicorn). Al usar `async def` y `await`, el servidor libera el hilo de ejecución "
        "durante operaciones de Entrada/Sortida (*I/O-bound*) para atender otras peticiones en el *Event Loop*, y permite lanzar tareas concurrentes "
        "con `asyncio.gather()`. Atención: usar `time.sleep()` (síncrono) dentro de una función `async def` bloquea por completo el Event Loop de Uvicorn; "
        "debe usarse `await asyncio.sleep()`."
    ),
    "uploadfile": (
        "**Explicación según los apuntes (`Desenvolupament Backend amb FastAPI.pdf` cap. 5 y `Integracio de Streamlit amb FastAPI.pdf` cap. 5)**:\n"
        "Enviar imágenes binarias codificadas en Base64 dentro de un JSON incrementa el tamaño un ~33% y penaliza la CPU. "
        "Por ello se utiliza `multipart/form-data`. En el cliente Streamlit se envía con `requests.post(url, files=...)` y en FastAPI se recibe con **`UploadFile`**, "
        "que emplea un fichero temporal híbrido (*spooled file*): mantiene los bytes en memoria RAM hasta un umbral de **1 MB** y vuelca el exceso a disco para evitar agotar la RAM (*Out of Memory*)."
    ),
    "depends": (
        "**Explicación según los apuntes (`Desenvolupament Backend amb FastAPI.pdf` cap. 6.3 / pág. 40-42 y `Exercicis FastAPI.pdf` prob. 7)**:\n"
        "El patrón de **Inyección de Dependencias (`Depends`)** en FastAPI evita la duplicación de código y el alto acoplamiento. "
        "Se ejecuta en 4 fases antes de entrar al endpoint: 1) Detección y resolución previa, 2) Extracción y transformación, "
        "3) Inyección directa al argumento de la ruta, y 4) Barrera de seguridad (si lanza `raise HTTPException`, corta la petición antes de ejecutar el endpoint)."
    ),
    "pydantic": (
        "**Explicación según los apuntes (`Desenvolupament Backend amb FastAPI.pdf` cap. 2)**:\n"
        "FastAPI delega la validación y el parseo de datos JSON en **Pydantic** mediante clases que heredan de `BaseModel` y restricciones con `Field(..., min_length=..., ge=..., le=...)`. "
        "Si un cliente envía un tipo incorrecto o incumple una restricción, FastAPI aborta la petición automáticamente devolviendo el código **HTTP 422 Unprocessable Entity** con el detalle de la ubicación del error (`loc`)."
    ),
    "callback": (
        "**Explicación según los apuntes (`Streamlit (Python).pdf` cap. 2.3 y 3.3)**:\n"
        "Un **callback** (`on_click=funcion`) es una función que Streamlit ejecuta **antes** de volver a lanzar el script de arriba abajo cuando el usuario interactúa con un widget. "
        "Esto evita que un texto mostrado en la parte superior de la página quede desactualizado respecto al nuevo valor de `st.session_state`. "
        "Por su parte, un **formulario (`st.form`)** agrupa varios controles en el navegador para evitar reejecuciones individuales hasta que se pulsa `st.form_submit_button()`."
    ),
}


def detectar_sintesis_tematica(pregunta):
    q = pregunta.lower()
    bloques = []
    if any(k in q for k in ("session_state", "sessio", "sesión", "sesion", "reexecu", "rerun")):
        bloques.append(SINTESIS_APUNTES["session_state"])
    if any(k in q for k in ("cache", "cache_data", "cache_resource", "lru_cache", "ttl", "hit", "miss")):
        bloques.append(SINTESIS_APUNTES["cache"])
    if any(k in q for k in ("unity", "unitywebrequest", "corutina", "coroutine", "yield", "awaitable", "jsonutility")):
        bloques.append(SINTESIS_APUNTES["unity"])
    if any(k in q for k in ("cors", "origen", "same-origin", "middleware")):
        bloques.append(SINTESIS_APUNTES["cors"])
    if any(k in q for k in ("jwt", "oauth", "token", "bcrypt", "autentica", "stateless", "contrasenya")):
        bloques.append(SINTESIS_APUNTES["jwt"])
    if any(k in q for k in ("async", "asincron", "asíncron", "await", "uvicorn", "event loop", "sleep", "gather")):
        bloques.append(SINTESIS_APUNTES["async"])
    if any(k in q for k in ("uploadfile", "imatge", "imagen", "multipart", "base64", "binari")):
        bloques.append(SINTESIS_APUNTES["uploadfile"])
    if any(k in q for k in ("depends", "dependenc", "injecci", "inyecci")):
        bloques.append(SINTESIS_APUNTES["depends"])
    if any(k in q for k in ("pydantic", "basemodel", "field", "422", "validaci")):
        bloques.append(SINTESIS_APUNTES["pydantic"])
    if any(k in q for k in ("callback", "on_click", "formulari", "st.form")):
        bloques.append(SINTESIS_APUNTES["callback"])
    return "\n\n".join(bloques)


def construir_respuesta(pregunta, proveedor, api_key, modelo):
    """
    Lógica estricta solicitada por el usuario:
    1) Busca en los documentos subidos a la web.
    2) Si encuentra la información en los documentos: explica el concepto y especifica exactamente
       en qué fichero(s) y página(s) se ha encontrado.
    3) Si NO se encuentra en los documentos: busca en Internet y avisa explícitamente de que
       la información no estaba en los documentos de la web y se ha buscado en Internet.
    """
    fragmentos = buscar_contexto_relevante(pregunta, top_k=4)
    sintesis = detectar_sintesis_tematica(pregunta)

    # CASO A: Información encontrada en los documentos de la web
    if fragmentos or sintesis:
        ficheros_citados = []
        for f in fragmentos:
            ref = f"`{f['fichero']}` ({f['seccion']}, pág. {f['pagina']})"
            if ref not in ficheros_citados:
                ficheros_citados.append(ref)

        encabezado_fuente = (
            "**ORIGEN DE LA INFORMACIÓN: DOCUMENTACIÓN DE LA ASIGNATURA**\n\n"
            "Esta consulta se ha resuelto utilizando los documentos subidos a la web"
            + (f": {', '.join(ficheros_citados)}." if ficheros_citados else ".")
        )

        # Si el usuario activó un modelo LLM (Groq/Ollama/Gemini), redactar la explicación basándose en los fragmentos
        explicacion_llm = None
        if not proveedor.startswith("Motor Documental") and (api_key or proveedor.startswith("Ollama")):
            contexto_rag = "\n\n".join(
                [f"FICHERO: {f['fichero']} | PÁGINA: {f['pagina']}\nCONTENIDO: {f['texto']}" for f in fragmentos]
            )
            prompt_sistema = (
                "Eres el asistente académico de la asignatura Realitat Augmentada amb Intel·ligència Artificial (UPC). "
                "No uses ningún emoji bajo ningún concepto. Explica de forma rigurosa y clara la respuesta basándote "
                "exclusivamente en los siguientes fragmentos extraídos de los documentos de la web, y menciona explícitamente "
                "en qué fichero y página se encuentra cada concepto.\n\n"
                f"{contexto_rag}\n\n{sintesis}"
            )
            try:
                explicacion_llm = consultar_ia_gratis(
                    proveedor,
                    api_key,
                    modelo,
                    [{"role": "system", "content": prompt_sistema}, {"role": "user", "content": pregunta}],
                )
            except Exception:
                explicacion_llm = None

        bloques_salida = [encabezado_fuente]
        if explicacion_llm:
            bloques_salida.append(explicacion_llm)
        else:
            if sintesis:
                bloques_salida.append(sintesis)
            if fragmentos:
                bloques_salida.append("#### Extractos verificados en los ficheros de la web")
                for idx, f in enumerate(fragmentos, 1):
                    extracto_corto = f["texto"][:650].replace("\n", " ")
                    bloques_salida.append(
                        f"**{idx}. Fichero: `{f['fichero']}` — Sección: {f['seccion']} — Página {f['pagina']}**\n"
                        f"> {extracto_corto}..."
                    )

        return "\n\n".join(bloques_salida), fragmentos, "documentos"

    # CASO B: NO se encuentra en los documentos de la web -> Búsqueda en Internet
    aviso_no_encontrado = (
        "**AVISO: INFORMACIÓN NO ENCONTRADA EN LOS DOCUMENTOS DE LA WEB — BÚSQUEDA EN INTERNET**\n\n"
        "Se han revisado todos los ficheros PDF de apuntes y ejercicios subidos a la plataforma y **esta información "
        "no figura en los documentos de la asignatura**. A continuación se presenta la información obtenida mediante "
        "consulta externa en Internet:"
    )

    resultados_web = buscar_en_internet(pregunta)
    bloques_web = [aviso_no_encontrado]

    if not proveedor.startswith("Motor Documental") and (api_key or proveedor.startswith("Ollama")):
        contexto_web = "\n\n".join(
            [f"FUENTE: {r['titulo']} ({r['url']})\nEXTRACTO: {r['extracto']}" for r in resultados_web]
        )
        prompt_web = (
            "Eres un asistente académico universitario. No uses ningún emoji. "
            "Informa primero de que esta consulta no aparece en los documentos PDF de la web de la asignatura y que "
            "se ha consultado en Internet. Explica el concepto de forma rigurosa apoyándote en estos resultados web:\n\n"
            f"{contexto_web}"
        )
        try:
            resp_llm_web = consultar_ia_gratis(
                proveedor,
                api_key,
                modelo,
                [{"role": "system", "content": prompt_web}, {"role": "user", "content": pregunta}],
            )
            bloques_web.append(resp_llm_web)
        except Exception:
            pass

    if resultados_web:
        for idx, r in enumerate(resultados_web, 1):
            bloques_web.append(
                f"**{idx}. {r['titulo']}** — Fuente externa: [{r['fuente']}]({r['url']})\n\n"
                f"{r['extracto']}"
            )
    else:
        bloques_web.append(
            "No se han encontrado artículos externos directos para los términos exactos de la búsqueda. "
            "Prueba a reformular la consulta con el término técnico principal."
        )

    return "\n\n".join(bloques_web), resultados_web, "internet"


# Métricas del corpus indexado
df_docs = escanear()
fragmentos_totales = obtener_fragmentos_corpus()
m1, m2, m3 = st.columns(3)
m1.metric("Ficheros PDF indexados", len(df_docs))
m2.metric("Páginas analizadas", len(fragmentos_totales))
m3.metric("Respaldo externo", "Búsqueda en Internet activa")

st.markdown("**Consultas frecuentes sobre los documentos de la asignatura:**")
s1, s2, s3, s4 = st.columns(4)
sugerencia = None
if s1.button("Conexión Unity y FastAPI (Corutinas)", use_container_width=True):
    sugerencia = "¿Cómo se comunica Unity con FastAPI usando UnityWebRequest y corutinas?"
if s2.button("Diferencia cache_data vs cache_resource", use_container_width=True):
    sugerencia = "¿Cuál es la diferencia entre st.cache_data, st.cache_resource y st.session_state?"
if s3.button("Seguridad OAuth2, JWT y CORS", use_container_width=True):
    sugerencia = "¿Cómo funcionan OAuth2, los tokens JWT y el middleware CORS en FastAPI?"
if s4.button("Subida de imágenes con UploadFile", use_container_width=True):
    sugerencia = "¿Por qué usamos UploadFile y multipart/form-data en lugar de Base64 para enviar imágenes?"

if "historial_asistente" not in st.session_state:
    st.session_state["historial_asistente"] = [
        {
            "role": "assistant",
            "content": (
                "Bienvenido al Asistente Documental de **Realitat Augmentada amb Intel·ligència Artificial**. "
                "Formula cualquier consulta sobre los apuntes o ejercicios (`Streamlit`, `FastAPI`, `Unity`, `Pydantic`, "
                "`CORS`, `JWT`, `Caching`, `Asincronía`). Si la información se encuentra en los PDFs de la web, te explicaré "
                "el concepto citando el fichero y la página exacta; si preguntas por un tema externo que no esté en los documentos, "
                "lo buscaré en Internet indicándotelo explícitamente."
            ),
        }
    ]

# Gestión de guardado y reinicio de conversación (como en el capítulo 9 de los apuntes de Streamlit)
col_acc1, col_acc2, col_acc3 = st.columns([3, 1.5, 1.5])
if col_acc3.button("Reiniciar conversación", use_container_width=True):
    st.session_state["historial_asistente"] = st.session_state["historial_asistente"][:1]
    st.rerun()

texto_export = json.dumps(
    {"versio": 1, "data": datetime.now().isoformat(), "missatges": st.session_state["historial_asistente"]},
    ensure_ascii=False,
    indent=2,
)
col_acc2.download_button(
    "Descargar conversación (.json)",
    data=texto_export.encode("utf-8"),
    file_name=f"conversa_raia_{uuid4().hex[:6]}.json",
    mime="application/json",
    use_container_width=True,
)

for msg in st.session_state["historial_asistente"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

pregunta_input = st.chat_input("Escribe tu consulta sobre los apuntes, ejercicios o cualquier concepto técnico...")
pregunta_activa = sugerencia or pregunta_input

if pregunta_activa:
    st.session_state["historial_asistente"].append({"role": "user", "content": pregunta_activa})
    with st.chat_message("user"):
        st.markdown(pregunta_activa)

    with st.chat_message("assistant"):
        with st.spinner("Verificando documentos de la web y preparando respuesta..."):
            texto_respuesta, fuentes, origen = construir_respuesta(
                pregunta_activa, proveedor, api_key, modelo
            )
            st.markdown(texto_respuesta)

    st.session_state["historial_asistente"].append(
        {"role": "assistant", "content": texto_respuesta, "origen": origen}
    )
