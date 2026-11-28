import streamlit as st

from config import ASIGNATURA
from utils import (
    buscar_contexto_relevante,
    consultar_ia_gratis,
    escanear,
    obtener_fragmentos_corpus,
)

st.markdown(
    """
    <div class="raia-hero" style="padding: 1.6rem 2.2rem;">
        <span class="raia-badge">ASISTENTE INTELIGENTE RAG</span>
        <span class="raia-badge">100% GRATIS · GROQ / HUGGINGFACE / GEMINI</span>
        <h1>🤖 Xatbot IA de la Asignatura</h1>
        <p style="margin-bottom:0;">
            Pregunta cualquier duda sobre apuntes, ejercicios o teoría de Realidad Aumentada e Inteligencia Artificial.
            El asistente busca automáticamente en todos los PDFs de la asignatura y te responde citando las páginas.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Detectar claves guardadas en st.secrets si existen
secret_groq = ""
secret_hf = ""
secret_gemini = ""
try:
    secret_groq = str(st.secrets.get("GROQ_API_KEY", ""))
    secret_hf = str(st.secrets.get("HF_API_KEY", ""))
    secret_gemini = str(st.secrets.get("GEMINI_API_KEY", ""))
except Exception:
    pass

with st.expander("⚙️ Configurar Motor de IA Gratuita (Groq / HuggingFace / Gemini / Local)", expanded=False):
    st.markdown(
        "El xatbot funciona **siempre**: si conectas una clave gratuita de **Groq**, **HuggingFace** o **Google Gemini**, "
        "generará explicaciones conversacionales completas usando tus PDFs como contexto (RAG). "
        "Si lo dejas sin clave, utilizará el **Motor RAG Local** integrado + base de conocimiento AR/IA."
    )
    c1, c2, c3 = st.columns([2, 2, 2])
    proveedor = c1.selectbox(
        "Proveedor de IA gratuito",
        [
            "Groq (Llama 3 / Mixtral - Gratis)",
            "HuggingFace Serverless (Qwen / Llama - Gratis)",
            "Google Gemini (Gemini 2.5 Flash - Gratis)",
            "Solo Motor RAG Local (Sin API Key)",
        ],
    )

    if proveedor.startswith("Groq"):
        modelos_disp = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768"]
        default_key = secret_groq
        ayuda_url = "Consigue tu clave gratis en https://console.groq.com/keys"
    elif proveedor.startswith("HuggingFace"):
        modelos_disp = ["Qwen/Qwen2.5-72B-Instruct", "meta-llama/Llama-3.1-8B-Instruct"]
        default_key = secret_hf
        ayuda_url = "Consigue tu token gratis en https://huggingface.co/settings/tokens"
    elif proveedor.startswith("Google"):
        modelos_disp = ["gemini-2.5-flash", "gemini-2.0-flash"]
        default_key = secret_gemini
        ayuda_url = "Consigue tu clave gratis en https://aistudio.google.com/apikey"
    else:
        modelos_disp = ["Motor Extractivo Local RAG"]
        default_key = ""
        ayuda_url = "No requiere clave externa."

    modelo = c2.selectbox("Modelo", modelos_disp)
    api_key = c3.text_input(
        "API Key gratuita (opcional si está en Secrets)",
        value=default_key,
        type="password",
        help=ayuda_url,
    )
    st.caption(f"💡 {ayuda_url}")


CONOCIMIENTO_BASE_RAIA = {
    "realidad aumentada": (
        "**Realidad Aumentada (AR)**: Tecnología que superpone elementos virtuales (gráficos 3D, texto, audio) "
        "sobre la visión del mundo real en tiempo real. A diferencia de la Realidad Virtual (VR), que aísla al usuario "
        "en un entorno 100% sintético, la AR combina el entorno físico con objetos virtuales registrados en 3D."
    ),
    "slam": (
        "**SLAM (Simultaneous Localization and Mapping)**: Algoritmo fundamental en Realidad Aumentada que permite a un "
        "dispositivo (móvil o gafas AR) construir un mapa 3D de un entorno desconocido mientras calcula simultáneamente "
        "su propia posición y orientación (pose de 6 grados de libertad - 6DoF) en tiempo real."
    ),
    "tracking": (
        "**Tracking (Seguimiento en AR)**: Proceso de estimar de forma continua la pose (posición 3D y orientación) de la "
        "cámara respecto al mundo real. Puede ser **basado en marcadores** (fiduciales como ArUco, QR) o **markerless** "
        "(basado en puntos característicos naturales como ORB, SIFT o SLAM visual-inercial)."
    ),
    "calibracion": (
        "**Calibración de Cámara**: Procedimiento para estimar los parámetros **intrínsecos** (distancia focal, centro óptico "
        "y coeficientes de distorsión de la lente) y **extrínsecos** (rotación y traslación en el espacio 3D) para proyectar "
        "correctamente objetos virtuales sobre la imagen real."
    ),
    "homografia": (
        "**Homografía**: Transformación proyectiva (matriz 3×3) que relaciona dos planos en el espacio. En AR se utiliza "
        "para proyectar imágenes o modelos 3D sobre superficies planas detectadas (como un marcador o una mesa)."
    ),
    "ia": (
        "**Inteligencia Artificial en AR**: Los modelos de Deep Learning (CNN, YOLO, Segment Anything, estimación de pose "
        "y profundidad monocular) permiten que la Realidad Aumentada comprenda la semántica de la escena: oclusión realista, "
        "detección de manos/rostros, segmentación de objetos y reconstrucción 3D neuronal (NeRF / Gaussian Splatting)."
    ),
}


def respuesta_local_inteligente(pregunta, fragmentos):
    """Genera una respuesta estructurada combinando los fragmentos de los PDFs y conceptos AR/IA."""
    partes = []
    q_low = pregunta.lower()

    # 1. Comprobar si pregunta por algún concepto clave de RAIA
    explicaciones = []
    for clave, texto in CONOCIMIENTO_BASE_RAIA.items():
        if clave in q_low or any(p in q_low for p in clave.split()):
            explicaciones.append(texto)

    if explicaciones:
        partes.append("### 🧠 Concepto Teórico (Base RAIA)\n" + "\n\n".join(explicaciones))

    # 2. Mostrar lo encontrado en los PDFs de apuntes y ejercicios
    if fragmentos:
        partes.append("### 📚 Información encontrada en tus Apuntes y Ejercicios")
        for i, f in enumerate(fragmentos, 1):
            partes.append(
                f"**{i}. [{f['seccion']} · {f['tema']}] {f['titulo']} (Pág. {f['pagina']})**\n"
                f"> *«…{f['texto']}…»*"
            )
    else:
        df = escanear()
        if df.empty:
            partes.append(
                "ℹ️ **Nota sobre tus archivos**: Actualmente no hay PDFs cargados en las carpetas `apuntes/` ni `ejercicios/`. "
                "En cuanto subas tus PDFs, buscaré directamente dentro de sus páginas."
            )
        else:
            partes.append(
                f"🔎 He revisado los **{len(df)} documentos** de la asignatura pero no he encontrado coincidencias exactas "
                "para esos términos. Prueba con palabras clave del temario o conecta una API Key gratuita arriba para una respuesta generativa libre."
            )

    if not explicaciones and not fragmentos:
        partes.insert(
            0,
            "¡Hola! Soy el **Asistente IA de Realitat Augmentada amb Intel·ligència Artificial**. "
            "Puedes preguntarme sobre **SLAM, Tracking 3D, Calibración de cámara, Homografías, Redes Neuronales en AR**, "
            "o sobre cualquier documento PDF de tus apuntes y ejercicios.",
        )

    return "\n\n".join(partes)


df_docs = escanear()
num_fragmentos = len(obtener_fragmentos_corpus())

m1, m2, m3 = st.columns(3)
m1.metric("Documentos indexados", len(df_docs))
m2.metric("Fragmentos de texto (RAG)", num_fragmentos)
m3.metric(
    "Modo activo",
    "IA Generativa + RAG" if (api_key and not proveedor.startswith("Solo")) else "RAG Local + Base AR/IA",
)

# Sugerencias rápidas
st.markdown("##### 💡 Preguntas rápidas sugeridas:")
s1, s2, s3, s4 = st.columns(4)
sugerencia = None
if s1.button("¿Qué es SLAM en Realidad Aumentada?", use_container_width=True):
    sugerencia = "¿Qué es SLAM en Realidad Aumentada y para qué sirve?"
if s2.button("¿Cómo funciona el Tracking y la calibración?", use_container_width=True):
    sugerencia = "Explícame cómo funciona el tracking 3D y la calibración de cámara en AR."
if s3.button("¿Cómo se combina la IA con la Realidad Aumentada?", use_container_width=True):
    sugerencia = "¿Cómo se aplica la Inteligencia Artificial y Visión por Computador en Realidad Aumentada?"
if s4.button("Resúmeme los apuntes y ejercicios", use_container_width=True):
    sugerencia = "Hazme un resumen de los apuntes y ejercicios disponibles en la asignatura."

if "mensajes_chat" not in st.session_state:
    st.session_state["mensajes_chat"] = [
        {
            "role": "assistant",
            "content": (
                f"¡Hola! 👋 Soy el xatbot inteligente de **{ASIGNATURA['titulo']}**. "
                "Estoy conectado a los apuntes y ejercicios de la asignatura. "
                "¿Qué duda de teoría, apuntes o ejercicios quieres resolver hoy?"
            ),
        }
    ]

# Botón para limpiar historial
col_top1, col_top2 = st.columns([5, 1])
if col_top2.button("🗑️ Limpiar xat", use_container_width=True):
    st.session_state["mensajes_chat"] = st.session_state["mensajes_chat"][:1]
    st.rerun()

# Mostrar historial
for msg in st.session_state["mensajes_chat"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("fuentes"):
            with st.expander(f"📎 Ver {len(msg['fuentes'])} fuente(s) de los PDFs consultadas"):
                for f in msg["fuentes"]:
                    st.markdown(
                        f"- **{f['seccion']} · {f['titulo']}** (Tema: *{f['tema']}*, Pág. {f['pagina']})"
                    )

pregunta_usuario = st.chat_input("Escribe tu pregunta sobre apuntes, ejercicios o teoría de AR/IA...")
pregunta_final = sugerencia or pregunta_usuario

if pregunta_final:
    st.session_state["mensajes_chat"].append({"role": "user", "content": pregunta_final})
    with st.chat_message("user"):
        st.markdown(pregunta_final)

    with st.chat_message("assistant"):
        with st.spinner("Analizando apuntes, ejercicios y teoría AR/IA..."):
            fragmentos = buscar_contexto_relevante(pregunta_final, top_k=5)
            contexto_txt = "\n\n".join(
                [
                    f"[{f['seccion']} - {f['tema']} - {f['titulo']} (Página {f['pagina']})]: {f['texto']}"
                    for f in fragmentos
                ]
            )

            respuesta_generada = None
            if api_key and not proveedor.startswith("Solo"):
                prompt_sistema = (
                    f"Eres el profesor asistente de la asignatura '{ASIGNATURA['titulo']}' (UPC). "
                    "Responde de forma clara, didáctica y bien estructurada en español o catalán según te pregunten. "
                    "Básate prioritariamente en los fragmentos de apuntes y ejercicios proporcionados a continuación, "
                    "citando el documento y página cuando los uses. Si los fragmentos no contienen la respuesta, "
                    "responde utilizando tus conocimientos de Realidad Aumentada, Visión por Computador e Inteligencia Artificial.\n\n"
                    f"FRAGMENTOS DEL MATERIAL DE LA ASIGNATURA:\n{contexto_txt if contexto_txt else 'No hay fragmentos específicos para esta búsqueda.'}"
                )
                mensajes_api = [{"role": "system", "content": prompt_sistema}]
                for m in st.session_state["mensajes_chat"][-6:]:
                    mensajes_api.append({"role": m["role"], "content": m["content"]})
                try:
                    respuesta_generada = consultar_ia_gratis(proveedor, api_key, modelo, mensajes_api)
                except Exception as e:
                    st.warning(
                        f"No se pudo conectar con la API externa ({e}). Mostrando respuesta con el Motor RAG Local:"
                    )

            if not respuesta_generada:
                respuesta_generada = respuesta_local_inteligente(pregunta_final, fragmentos)

            st.markdown(respuesta_generada)
            if fragmentos:
                with st.expander(f"📎 Ver {len(fragmentos)} fuente(s) de los PDFs consultadas"):
                    for f in fragmentos:
                        st.markdown(
                            f"- **{f['seccion']} · {f['titulo']}** (Tema: *{f['tema']}*, Pág. {f['pagina']})"
                        )

    st.session_state["mensajes_chat"].append(
        {"role": "assistant", "content": respuesta_generada, "fuentes": fragmentos}
    )
