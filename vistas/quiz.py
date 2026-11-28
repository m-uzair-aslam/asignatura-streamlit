import random
import re
import streamlit as st

from utils import obtener_fragmentos_corpus, top_conceptos_clave

st.markdown(
    """
    <div class="raia-hero" style="padding: 1.6rem 2.2rem;">
        <span class="raia-badge">GAMIFICACIÓN & AUTOEVALUACIÓN</span>
        <span class="raia-badge">INTERACTIVO</span>
        <h1>🎯 Quiz de Realidad Aumentada & IA</h1>
        <p style="margin-bottom:0;">
            Pon a prueba tus conocimientos sobre conceptos fundamentales de Realidad Aumentada, Visión por Computador,
            Deep Learning y el contenido extraído directamente de tus PDFs.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

PREGUNTAS_BASE = [
    {
        "pregunta": "¿Qué significa el acrónimo SLAM en el contexto de la Realidad Aumentada?",
        "opciones": [
            "Simultaneous Localization and Mapping",
            "Spatial Light Augmented Modeling",
            "Synthetic Learning and Motion",
            "Surface Localization and Marker-tracking",
        ],
        "correcta": 0,
        "explicacion": "SLAM (Simultaneous Localization and Mapping) permite construir un mapa 3D del entorno mientras se estima la pose del dispositivo en tiempo real.",
    },
    {
        "pregunta": "¿Cuántos grados de libertad (DoF) estima un sistema de tracking 3D completo en Realidad Aumentada?",
        "opciones": [
            "3 grados de libertad (solo rotación: pitch, yaw, roll)",
            "6 grados de libertad (3 de traslación X, Y, Z + 3 de rotación)",
            "9 grados de libertad (posición, velocidad y aceleración)",
            "2 grados de libertad (coordenadas X, Y en pantalla)",
        ],
        "correcta": 1,
        "explicacion": "El tracking 6DoF estima la posición 3D (X, Y, Z) y la orientación 3D (roll, pitch, yaw) de la cámara respecto al entorno real.",
    },
    {
        "pregunta": "¿Qué transformación geométrica relaciona dos planos mediante una matriz 3×3 en Visión por Computador y AR?",
        "opciones": [
            "Transformada de Fourier",
            "Homografía proyectiva",
            "Convolución espacial",
            "Cuaternión unitario",
        ],
        "correcta": 1,
        "explicacion": "Una homografía relaciona puntos entre dos superficies planas (por ejemplo, el plano de un marcador ArUco y el plano de la imagen de la cámara).",
    },
    {
        "pregunta": "¿Cuál es la función principal de los parámetros intrínsecos en la calibración de una cámara?",
        "opciones": [
            "Determinar la iluminación ambiental de la habitación",
            "Modelar la geometría interna de la cámara (distancia focal, centro óptico y distorsión)",
            "Conectar la cámara por Bluetooth o Wi-Fi con el servidor",
            "Entrenar una red neuronal recurrente",
        ],
        "correcta": 1,
        "explicacion": "La matriz intrínseca K contiene las distancias focales (fx, fy) y el punto principal (cx, cy), indispensables para alinear objetos 3D virtuales con la lente real.",
    },
    {
        "pregunta": "¿Qué ventaja aporta el Deep Learning (IA) a la oclusión en Realidad Aumentada?",
        "opciones": [
            "Permite segmentar objetos reales y estimar profundidad para que tapen de forma realista a los objetos virtuales",
            "Elimina la necesidad de tener una cámara en el dispositivo",
            "Reemplaza los píxeles por vectores de audio",
            "Impide que los objetos 3D tengan texturas",
        ],
        "correcta": 0,
        "explicacion": "Con redes de segmentación semántica y estimación de profundidad monocular, el sistema sabe qué objetos reales están delante del objeto virtual.",
    },
    {
        "pregunta": "¿Qué técnica reciente de IA permite reconstruir escenas 3D fotorrealistas en tiempo real a partir de varias fotografías?",
        "opciones": [
            "3D Gaussian Splatting y NeRF (Neural Radiance Fields)",
            "Algoritmo K-Means básico",
            "Regresión lineal simple",
            "Filtro Sobel 1D",
        ],
        "correcta": 0,
        "explicacion": "Tanto NeRF como 3D Gaussian Splatting sintetizan vistas 3D fotorrealistas aprendiendo la representación volumétrica o de gaussianas 3D de la escena.",
    },
]


def generar_preguntas_de_pdfs():
    """Genera preguntas dinámicas tipo cloze (rellenar concepto) a partir de los PDFs si existen."""
    fragmentos = obtener_fragmentos_corpus()
    conceptos = [c for c, _ in top_conceptos_clave(30) if len(c) >= 5]
    preguntas_dinamicas = []
    if len(fragmentos) < 2 or len(conceptos) < 4:
        return preguntas_dinamicas

    for f in fragmentos[:15]:
        for c in conceptos:
            patron = re.compile(rf"\b{re.escape(c)}\b", re.IGNORECASE)
            if patron.search(f["texto"]):
                hueco = patron.sub("________", f["texto"], count=1)
                distractores = [x for x in conceptos if x != c][:3]
                if len(distractores) == 3:
                    opciones = [c.capitalize()] + [d.capitalize() for d in distractores]
                    random.Random(f["titulo"] + c).shuffle(opciones)
                    idx_correcta = opciones.index(c.capitalize())
                    preguntas_dinamicas.append({
                        "pregunta": f"Según el documento '{f['titulo']}' (Pág. {f['pagina']}), completa el fragmento:\n\n«…{hueco[:260]}…»",
                        "opciones": opciones,
                        "correcta": idx_correcta,
                        "explicacion": f"Extraído de {f['seccion']} · {f['titulo']} (Tema: {f['tema']}, Pág. {f['pagina']}).",
                    })
                    break
        if len(preguntas_dinamicas) >= 3:
            break
    return preguntas_dinamicas


todas_preguntas = PREGUNTAS_BASE + generar_preguntas_de_pdfs()

with st.form("form_quiz"):
    respuestas_usuario = {}
    for idx, q in enumerate(todas_preguntas):
        st.markdown(f"#### {idx + 1}. {q['pregunta']}")
        respuestas_usuario[idx] = st.radio(
            "Selecciona una respuesta:",
            q["opciones"],
            key=f"quiz_q_{idx}",
            index=None,
            label_visibility="collapsed",
        )
        st.divider()

    comprobar = st.form_submit_button("✨ Comprobar respuestas", use_container_width=True, type="primary")

if comprobar:
    aciertos = 0
    sin_responder = 0
    for idx, q in enumerate(todas_preguntas):
        eleccion = respuestas_usuario.get(idx)
        correcta_txt = q["opciones"][q["correcta"]]
        if eleccion is None:
            sin_responder += 1
            st.warning(f"**Pregunta {idx + 1}**: Sin responder. La respuesta correcta era **{correcta_txt}**.")
        elif eleccion == correcta_txt:
            aciertos += 1
            st.success(f"**Pregunta {idx + 1}**: ¡Correcto! ({correcta_txt}) — {q['explicacion']}")
        else:
            st.error(
                f"**Pregunta {idx + 1}**: Incorrecto (marcaste *{eleccion}*). "
                f"La correcta es **{correcta_txt}**. — {q['explicacion']}"
            )

    nota = (aciertos / len(todas_preguntas)) * 10
    st.session_state["mejor_nota_quiz"] = max(st.session_state.get("mejor_nota_quiz", 0.0), nota)

    c1, c2, c3 = st.columns(3)
    c1.metric("Aciertos", f"{aciertos} / {len(todas_preguntas)}")
    c2.metric("Puntuación", f"{nota:.1f} / 10")
    c3.metric("Tu récord en la sesión", f"{st.session_state['mejor_nota_quiz']:.1f} / 10")

    if aciertos >= len(todas_preguntas) * 0.8:
        st.balloons()
