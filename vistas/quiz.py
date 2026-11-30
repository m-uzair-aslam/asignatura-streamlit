import streamlit as st

from utils import cabecera_universitaria

cabecera_universitaria(
    kicker="AVALUACIÓ FORMATIVA OFICIAL · BASADA EN ELS DOCUMENTS DEL CURS",
    titulo="Cuestionario de Autoevaluación de la Asignatura",
    subtitulo=(
        "Todas las preguntas de este cuestionario han sido extraídas directamente de los apuntes y colecciones "
        "de problemas subidos a la web: Streamlit (Python), Desenvolupament Backend amb FastAPI, "
        "Integració de Streamlit amb FastAPI y Connexió entre Unity i FastAPI."
    ),
)

BANCO_PREGUNTAS = [
    {
        "bloque": "Arquitectura & Integració",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pág. 1) / Integracio de Streamlit amb FastAPI.pdf (pág. 1-2)",
        "pregunta": "En la arquitectura cliente-servidor desacoplada de la asignatura, ¿cuál es el rol exacto de cada una de las tres tecnologías principales?",
        "opciones": [
            "Unity (C#) es el entorno inmersivo 3D (frontend interactivo), FastAPI (Python) es el servidor central y motor de IA (backend), y Streamlit (Python) es el panel web de soporte y pruebas.",
            "Unity ejecuta las redes neuronales en Python, FastAPI dibuja la escena 3D y Streamlit actúa como base de datos relacional.",
            "Tanto Unity como FastAPI se ejecutan dentro del navegador del usuario mediante WebSockets sin necesidad de peticiones HTTP.",
            "Streamlit compila el código C# de Unity para convertirlo en hojas de cálculo Excel.",
        ],
        "correcta": 0,
        "explicacion": "Según la tabla de arquitectura del proyecto (pág. 1 de 'Desenvolupament Backend amb FastAPI.pdf'), Unity (C#) es el frontend interactiu 3D, FastAPI (Python) el backend i motor d'IA, y Streamlit (Python) el frontend web de proves.",
    },
    {
        "bloque": "Streamlit · Execució i Estat",
        "fuente": "Streamlit (Python).pdf (pág. 4-7) / Exercicis Streamlit.pdf (Problema 1 y 2)",
        "pregunta": "¿Qué ocurre en Streamlit cuando el usuario modifica un filtro o pulsa un botón y cómo afecta a las variables?",
        "opciones": [
            "El servidor de Streamlit se apaga y borra tanto las variables normales como st.session_state y la memoria caché.",
            "Streamlit vuelve a ejecutar el archivo Python completo de arriba abajo: las variables normales se reinicializan según el código, pero st.session_state conserva sus valores dentro de la misma sesión y la caché permite recuperar datos de llamadas anteriores.",
            "Si existe una función decorada con @st.cache_resource, el script de Python ya no se vuelve a ejecutar al mover un filtro.",
            "st.session_state guarda los datos permanentemente en el disco duro del usuario aunque cierre el navegador.",
        ],
        "correcta": 1,
        "explicacion": "Como detalla la Solución 1 de 'Solucions Exercicis Streamlit.pdf', Streamlit reejecuta el script de arriba abajo en cada interacción; las variables normales se reasignan, st.session_state conserva valores entre reejecuciones de la misma sesión, y la caché evita repetir el cuerpo de la función.",
    },
    {
        "bloque": "Streamlit · Callbacks i Formularis",
        "fuente": "Streamlit (Python).pdf (pág. 6-7, 11-14) / Exercicis Streamlit.pdf (Problema 2 y 6)",
        "pregunta": "En un contador en Streamlit donde st.write(st.session_state.peces) se coloca antes del botón, ¿por qué al usar on_click=revisar (Callback) el valor mostrado ya aparece actualizado en el primer clic?",
        "opciones": [
            "Porque el callback se ejecuta antes de la reejecución del cuerpo principal del script, de modo que al llegar a st.write() el estado de sesión ya está actualizado.",
            "Porque on_click evita que el script de Python vuelva a ejecutarse.",
            "Porque los callbacks modifican el HTML en el navegador sin pasar por el servidor Tornado.",
            "Porque on_click convierte automáticamente el botón en una base de datos SQL.",
        ],
        "correcta": 0,
        "explicacion": "Según 'Streamlit (Python).pdf' (pág. 7) y la Solución 2 (Versió C), cuando se produce una acción con callback, Streamlit: 1) actualiza la entrada en st.session_state, 2) ejecuta el callback, y 3) vuelve a ejecutar el programa de arriba abajo.",
    },
    {
        "bloque": "Streamlit · Memòria Cache",
        "fuente": "Streamlit (Python).pdf (pág. 40-44) / Exercicis Streamlit.pdf (Problema 4, 5 y 7)",
        "pregunta": "¿Cuál es la diferencia fundamental entre @st.cache_data y @st.cache_resource, y qué ocurre si un argumento empieza por guion bajo (como _treballador_id)?",
        "opciones": [
            "st.cache_data devuelve una copia nueva de datos serializables (DataFrames, listas) en cada Cache Hit, mientras que st.cache_resource devuelve la misma instancia compartida (Singleton, ej. modelos ML). Un prefijo '_' hace que ese argumento NO participe en la clave de caché.",
            "st.cache_resource hace una copia independiente por usuario y el guion bajo '_' encripta el parámetro por seguridad.",
            "Ambos decoradores hacen exactamente lo mismo, pero st.cache_data solo funciona con ficheros Excel.",
            "Si una función tiene @st.cache_data(ttl=300), Streamlit lanza un hilo automático que consulta al servidor cada 5 minutos aunque nadie use la web.",
        ],
        "correcta": 0,
        "explicacion": "En 'Streamlit (Python).pdf' (pág. 40-44) y en las Soluciones 3 y 4 se explica que st.cache_data retorna copias nuevas, st.cache_resource comparte una única instancia en RAM, y el prefijo '_' excluye al argumento del hash de la clave de caché.",
    },
    {
        "bloque": "FastAPI · Asincronia i Event Loop",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pág. 18-20) / Exercicis FastAPI.pdf (Problema 1)",
        "pregunta": "Si declaramos un endpoint con 'async def' en FastAPI pero dentro llamamos dos veces a una función que usa 'time.sleep(2.0)', ¿qué sucede?",
        "opciones": [
            "Tarda 4 segundos y bloquea por completo el Event Loop de Uvicorn durante ese tiempo, impidiendo atender a cualquier otro cliente concurrente. Para concurrencia real de 2 segundos debe usarse 'await asyncio.sleep(2.0)' con 'asyncio.gather()'.",
            "Por el simple hecho de poner 'async def', Python paraleliza automáticamente time.sleep(2.0) en 2 segundos sin bloquear nada.",
            "FastAPI devuelve un error HTTP 422 Unprocessable Entity.",
            "Uvicorn reinicia el servidor automáticamente cada vez que detecta time.sleep().",
        ],
        "correcta": 0,
        "explicacion": "Según el capítulo 3.1 de 'Desenvolupament Backend amb FastAPI.pdf' y el Problema 1 de 'Exercicis FastAPI.pdf', time.sleep() es bloqueante y congela el Event Loop; se debe usar await asyncio.sleep() y asyncio.gather() para ejecutar ambas esperas I/O de forma concurrente en 2 segundos.",
    },
    {
        "bloque": "FastAPI · Processament d'Imatges i UploadFile",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pág. 28-30) / Exercicis FastAPI.pdf (Problema 2)",
        "pregunta": "¿Por qué en el endpoint POST /process utilizamos multipart/form-data y la clase UploadFile de FastAPI en lugar de enviar la imagen en Base64 dentro de un JSON?",
        "opciones": [
            "Porque Base64 incrementa el tamaño un ~33% y gasta CPU, mientras que UploadFile usa un fichero temporal híbrido que mantiene los datos en RAM solo hasta 1 MB y vuelca el exceso a disco duro, evitando saturar la memoria RAM (Out of Memory).",
            "Porque JSON no permite cadenas de texto de más de 256 caracteres.",
            "Porque UploadFile comprime automáticamente las imágenes a formato WebP en la tarjeta gráfica.",
            "Porque FastAPI no soporta peticiones POST con cuerpo JSON.",
        ],
        "correcta": 0,
        "explicacion": "En la página 28 de 'Desenvolupament Backend amb FastAPI.pdf' y el Problema 2 de 'Exercicis FastAPI.pdf' se explica que UploadFile mantiene el consumo de RAM controlado con un límite por defecto de 1 MB antes de usar disco temporal.",
    },
    {
        "bloque": "FastAPI · Pydantic, Path i Query Parameters",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pág. 6-8, 12-15) / Exercicis FastAPI.pdf (Problema 3 y 10)",
        "pregunta": "En la petición 'GET /cataleg/Antoni%20Gaudí?any_minim=1880&limit=cinc' donde 'limit: int = 10', ¿qué ocurre exactamente en FastAPI?",
        "opciones": [
            "'Antoni Gaudí' es un Dynamic Path Parameter, 'any_minim' y 'limit' son Query Parameters, y como 'cinc' no es un entero válido, Pydantic aborta la petición antes de entrar a la función y devuelve HTTP 422 Unprocessable Entity con un JSON detallando el error.",
            "FastAPI convierte la palabra 'cinc' en el número 5 automáticamente usando inteligencia artificial.",
            "Devuelve un error HTTP 500 Internal Server Error después de ejecutar toda la función.",
            "Ignora el parámetro limit y borra el archivo obres.xlsx.",
        ],
        "correcta": 0,
        "explicacion": "Según las páginas 6-8 y 12-15 de 'Desenvolupament Backend amb FastAPI.pdf' y el Problema 10 de 'Exercicis FastAPI.pdf', Pydantic valida los tipos declarados y devuelve automáticamente HTTP 422 Unprocessable Entity si no coinciden.",
    },
    {
        "bloque": "FastAPI · Seguretat CORS, OAuth2 i JWT",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pág. 31-38) / Exercicis FastAPI.pdf (Problema 4, 5 y 8)",
        "pregunta": "Respecto a la seguridad con OAuth2 y tokens JWT (Header.Payload.Signature) en FastAPI, ¿cuál de las siguientes afirmaciones es cierta?",
        "opciones": [
            "El sistema es sin estado (Stateless) porque el servidor valida el token recalculando la firma HMAC-SHA256 con su SECRET_KEY sin consultar la base de datos en cada petición; además, nunca debe guardarse la contraseña en el Payload porque está codificado en Base64Url, no encriptado.",
            "El Payload de un JWT está encriptado militarmente y es seguro guardar allí la contraseña en texto plano.",
            "Si un atacante cambia el campo 'sub' de 'alumne' a 'professor' sin conocer la SECRET_KEY, FastAPI acepta el token como válido.",
            "CORS sirve para encriptar los cables de red en sustitución de HTTPS/TLS.",
        ],
        "correcta": 0,
        "explicacion": "En las páginas 34-36 de 'Desenvolupament Backend amb FastAPI.pdf' se destaca que el Header y el Payload solo están codificados en Base64Url (cualquiera puede leerlos en jwt.io) y que la autenticidad e integridad la garantiza la firma HMAC-SHA256 con SECRET_KEY.",
    },
    {
        "bloque": "FastAPI · Injecció de Dependències i Caching",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pág. 40-46) / Exercicis FastAPI.pdf (Problema 6, 7 y 9)",
        "pregunta": "¿Por qué no podemos pasar directamente un objeto UploadFile como argumento a una función decorada con @lru_cache en Python, y cómo se resuelve en el Problema 9?",
        "opciones": [
            "Porque @lru_cache exige que todos los argumentos sean 'hashables' (inmutables), y UploadFile no lo es; se resuelve leyendo los bytes asíncronamente, calculando su hash hexadecimal SHA-256 (str) y pasando ese hash como argumento a la función con caché.",
            "Porque @lru_cache solo acepta números enteros menores que 100.",
            "Porque @lru_cache requiere tener instalado un servidor Redis externo.",
            "Porque UploadFile ya incluye su propia red neuronal interna.",
        ],
        "correcta": 0,
        "explicacion": "Según el Problema 9 de 'Exercicis FastAPI.pdf' y el capítulo 7 de los apuntes de FastAPI, @lru_cache almacena los resultados en un diccionario indexado por los argumentos, por lo que estos deben ser hashables (como el string hexadecimal del SHA-256 de la imagen).",
    },
    {
        "bloque": "Unity i FastAPI · Comunicació HTTP",
        "fuente": "Connexio entre Unity i FastAPI.pdf (pág. 1-14)",
        "pregunta": "¿Cómo gestiona Unity (C#) el envío de una petición HTTP a FastAPI sin congelar la actualización de los fotogramas de la escena 3D?",
        "opciones": [
            "Mediante una corutina (IEnumerator iniciada con StartCoroutine y pausada con 'yield return peticio.SendWebRequest()') o mediante 'async / await' con el tipo Awaitable en Unity 6, comprobando después 'peticio.result == UnityWebRequest.Result.Success'.",
            "Colocando una llamada bloqueante dentro del método Update() en cada fotograma sin usar corutinas.",
            "Importando directamente el archivo main.py de FastAPI dentro del compilador de C#.",
            "Confiando en que cualquier respuesta con código HTTP 404 o 422 se convierte automáticamente en un objeto DecisioRobot válido.",
        ],
        "correcta": 0,
        "explicacion": "Según 'Connexio entre Unity i FastAPI.pdf' (pág. 3-4 y 12-13), Unity pausa únicamente la corutina (con yield return) o el método async (con await) en el hilo principal mientras la escena continúa actualizándose, y verifica peticio.result, responseCode y error antes de deserializar el JSON con JsonUtility.",
    },
]

# Filtro por bloque temático
bloques_disponibles = ["Todos los bloques"] + sorted(list({q["bloque"] for q in BANCO_PREGUNTAS}))
col_f1, col_f2 = st.columns([3, 1])
bloque_sel = col_f1.selectbox("Filtrar preguntas por bloque temático de los apuntes", bloques_disponibles)

if bloque_sel == "Todos los bloques":
    preguntas_activas = BANCO_PREGUNTAS
else:
    preguntas_activas = [q for q in BANCO_PREGUNTAS if q["bloque"] == bloque_sel]

col_f2.metric("Preguntas seleccionadas", len(preguntas_activas))

with st.form("form_autoevaluacion"):
    respuestas = {}
    for idx, q in enumerate(preguntas_activas):
        st.markdown(
            f'<span class="upc-tag-blue">{q["bloque"]}</span> '
            f'<span class="upc-tag">Fuente: {q["fuente"]}</span>',
            unsafe_allow_html=True,
        )
        st.markdown(f"#### {idx + 1}. {q['pregunta']}")
        respuestas[idx] = st.radio(
            "Selecciona una opción:",
            q["opciones"],
            key=f"q_oficial_{idx}_{bloque_sel}",
            index=None,
            label_visibility="collapsed",
        )
        st.divider()

    evaluar = st.form_submit_button("Corregir cuestionario", use_container_width=True, type="primary")

if evaluar:
    aciertos = 0
    en_blanco = 0
    for idx, q in enumerate(preguntas_activas):
        eleccion = respuestas.get(idx)
        correcta_txt = q["opciones"][q["correcta"]]
        if eleccion is None:
            en_blanco += 1
            st.warning(
                f"**Pregunta {idx + 1} [Sin responder]** — Respuesta correcta: **{correcta_txt}**\n\n"
                f"*Referencia ({q['fuente']})*: {q['explicacion']}"
            )
        elif eleccion == correcta_txt:
            aciertos += 1
            st.success(
                f"**Pregunta {idx + 1} [Correcta]** — {correcta_txt}\n\n"
                f"*Referencia ({q['fuente']})*: {q['explicacion']}"
            )
        else:
            st.error(
                f"**Pregunta {idx + 1} [Incorrecta]** — Seleccionaste: *{eleccion}*\n\n"
                f"**Respuesta correcta**: {correcta_txt}\n\n"
                f"*Referencia ({q['fuente']})*: {q['explicacion']}"
            )

    nota = (aciertos / len(preguntas_activas)) * 10 if preguntas_activas else 0.0
    st.session_state["mejor_nota_quiz"] = max(st.session_state.get("mejor_nota_quiz", 0.0), nota)

    r1, r2, r3 = st.columns(3)
    r1.metric("Respuestas correctas", f"{aciertos} / {len(preguntas_activas)}")
    r2.metric("Calificación sobre 10", f"{nota:.1f} / 10")
    r3.metric("Mejor calificación en sesión", f"{st.session_state['mejor_nota_quiz']:.1f} / 10")
