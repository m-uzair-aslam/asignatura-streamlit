import streamlit as st

from utils import cabecera_universitaria

cabecera_universitaria(
    kicker="AVALUACIÓ FORMATIVA BASADA EN ELS APUNTS",
    titulo="Qüestionari d'Autoavaluació de l'Assignatura",
    subtitulo=(
        "Totes les preguntes d'aquest qüestionari han estat extretes directament dels apunts i col·leccions "
        "de problemes pujats a la web: Streamlit (Python), Desenvolupament Backend amb FastAPI, "
        "Integració de Streamlit amb FastAPI i Connexió entre Unity i FastAPI."
    ),
)

BANCO_PREGUNTAS = [
    {
        "bloque": "Arquitectura i Integració",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 1) / Integracio de Streamlit amb FastAPI.pdf (pàg. 1-2)",
        "pregunta": "En l'arquitectura client-servidor desacoblada del projecte, quin és el rol exacte de cadascuna de les tres tecnologies principals?",
        "opciones": [
            "Unity (C#) és l'entorn immersiu 3D (frontend interactiu), FastAPI (Python) és el servidor central i motor d'IA (backend), i Streamlit (Python) és el panell web de suport i proves.",
            "Unity executa les xarxes neuronals en Python, FastAPI dibuixa l'escena 3D i Streamlit actua com a base de dades relacional.",
            "Tant Unity com FastAPI s'executen dins del navegador de l'usuari mitjançant WebSockets sense necessitat de peticions HTTP.",
            "Streamlit compila el codi C# de Unity per convertir-lo en fulls de càlcul Excel.",
        ],
        "correcta": 0,
        "explicacion": "Segons la taula d'arquitectura del projecte (pàg. 1 de 'Desenvolupament Backend amb FastAPI.pdf'), Unity (C#) és el frontend interactiu 3D, FastAPI (Python) el backend i motor d'IA, i Streamlit (Python) el frontend web de proves.",
    },
    {
        "bloque": "Streamlit · Execució i Estat",
        "fuente": "Streamlit (Python).pdf (pàg. 4-7) / Exercicis Streamlit.pdf (Problemes 1 i 2)",
        "pregunta": "Què passa a Streamlit quan l'usuari mou un filtre o prem un botó, i com afecta això a les variables?",
        "opciones": [
            "El servidor d'Streamlit s'apaga i esborra tant les variables normals com st.session_state i la memòria cau.",
            "Streamlit torna a executar el fitxer Python sencer de dalt a baix: les variables normals es tornen a assignar segons el codi, però st.session_state conserva els valors dins de la mateixa sessió i la memòria cau permet recuperar dades o recursos de crides anteriors.",
            "Si hi ha una funció decorada amb @st.cache_resource, el fitxer Python ja no es torna a executar en moure un filtre.",
            "st.session_state desa les dades permanentment al disc dur de l'usuari encara que tanqui el navegador.",
        ],
        "correcta": 1,
        "explicacion": "Com detalla la Solució 1 de 'Solucions Exercicis Streamlit.pdf', Streamlit reexecuta l'script de dalt a baix a cada interacció; les variables normals es reassignen, st.session_state conserva valors entre reexecucions de la mateixa sessió i la memòria cau evita repetir el cos de la funció.",
    },
    {
        "bloque": "Streamlit · Callbacks i Formularis",
        "fuente": "Streamlit (Python).pdf (pàg. 6-7, 11-14) / Exercicis Streamlit.pdf (Problemes 2 i 6)",
        "pregunta": "En un comptador a Streamlit on st.write(st.session_state.peces) es posa abans del botó, per què en utilitzar on_click=revisar (Callback) el valor mostrat ja surt actualitzat al primer clic?",
        "opciones": [
            "Perquè el callback s'executa abans de la nova execució del cos principal del fitxer, de manera que quan el programa arriba a st.write() l'estat de sessió ja incorpora l'increment.",
            "Perquè on_click impedeix que el programa de Python es torni a executar.",
            "Perquè els callbacks modifiquen l'HTML directament al navegador sense passar pel servidor Tornado.",
            "Perquè on_click converteix automàticament el botó en una base de dades SQL.",
        ],
        "correcta": 0,
        "explicacion": "Segons 'Streamlit (Python).pdf' (pàg. 7) i la Solució 2 (Versió C), quan es produeix una acció amb callback, Streamlit: 1) actualitza l'entrada a st.session_state, 2) executa el callback, i 3) torna a executar el programa de dalt a baix.",
    },
    {
        "bloque": "Streamlit · Memòria Cau",
        "fuente": "Streamlit (Python).pdf (pàg. 40-44) / Exercicis Streamlit.pdf (Problemes 4, 5 i 7)",
        "pregunta": "Quina és la diferència fonamental entre @st.cache_data i @st.cache_resource, i què passa si un paràmetre comença per guió baix (com _treballador_id)?",
        "opciones": [
            "st.cache_data retorna una còpia nova de dades serialitzables (DataFrames, llistes) a cada Cache Hit, mentre que st.cache_resource retorna la mateixa instància compartida (Singleton, ex. models d'IA). Un prefix '_' fa que aquell argument NO participi en la clau de la memòria cau.",
            "st.cache_resource fa una còpia independent per a cada usuari i el guió baix '_' encripta el paràmetre per seguretat.",
            "Tots dos decoradors fan exactament el mateix, però st.cache_data només funciona amb fitxers Excel.",
            "Si una funció té @st.cache_data(ttl=300), Streamlit executa una consulta automàtica cada 5 minuts encara que ningú toqui la pàgina.",
        ],
        "correcta": 0,
        "explicacion": "A 'Streamlit (Python).pdf' (pàg. 40-44) i a les Solucions 3 i 4 s'explica que st.cache_data retorna còpies noves, st.cache_resource comparteix una única instància a la RAM, i el prefix '_' exclou l'argument de la clau de memòria cau.",
    },
    {
        "bloque": "FastAPI · Asincronia i Event Loop",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 18-20) / Exercicis FastAPI.pdf (Problema 1)",
        "pregunta": "Si declarem un endpoint amb 'async def' a FastAPI però a dins cridem dues vegades una funció que fa servir 'time.sleep(2.0)', què succeeix?",
        "opciones": [
            "Triga 4 segons i bloqueja completament l'Event Loop d'Uvicorn durant aquest temps, impedint atendre cap altre client concurrent. Per a concurrència real en 2 segons cal usar 'await asyncio.sleep(2.0)' amb 'asyncio.gather()'.",
            "Pel simple fet de posar 'async def', Python paral·lelitza automàticament time.sleep(2.0) en 2 segons sense bloquejar res.",
            "FastAPI retorna un error HTTP 422 Unprocessable Entity.",
            "Uvicorn reinicia el servidor automàticament cada vegada que detecta time.sleep().",
        ],
        "correcta": 0,
        "explicacion": "Segons el capítol 3.1 de 'Desenvolupament Backend amb FastAPI.pdf' i el Problema 1 d''Exercicis FastAPI.pdf', time.sleep() és bloquejant i congela l'Event Loop; cal utilitzar await asyncio.sleep() i asyncio.gather() per executar totes dues esperes I/O en paral·lel en 2 segons.",
    },
    {
        "bloque": "FastAPI · Processament d'Imatges i UploadFile",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 28-30) / Exercicis FastAPI.pdf (Problema 2)",
        "pregunta": "Per què a l'endpoint POST /process utilitzem multipart/form-data i la classe UploadFile de FastAPI en lloc d'enviar la imatge en Base64 dins d'un JSON?",
        "opciones": [
            "Perquè Base64 incrementa la mida un ~33% i malgasta CPU, mentre que UploadFile utilitza un fitxer temporal híbrid que manté les dades a la memòria RAM només fins a 1 MB i bolca l'excedent al disc dur, evitant esgotar la RAM (Out of Memory).",
            "Perquè el format JSON no admet cadenes de text de més de 256 caràcters.",
            "Perquè UploadFile comprimeix automàticament les imatges a format WebP a la targeta gràfica.",
            "Perquè FastAPI no admet peticions POST amb cos JSON.",
        ],
        "correcta": 0,
        "explicacion": "A la pàgina 28 de 'Desenvolupament Backend amb FastAPI.pdf' i al Problema 2 d''Exercicis FastAPI.pdf' s'explica que UploadFile manté el consum de RAM controlat amb un llindar per defecte d'1 MB abans de fer servir un fitxer temporal al disc.",
    },
    {
        "bloque": "FastAPI · Pydantic, Path i Query Parameters",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 6-8, 12-15) / Exercicis FastAPI.pdf (Problemes 3 i 10)",
        "pregunta": "En la petició 'GET /cataleg/Antoni%20Gaudí?any_minim=1880&limit=cinc' on 'limit: int = 10', què passa exactament a FastAPI?",
        "opciones": [
            "'Antoni Gaudí' és un Dynamic Path Parameter, 'any_minim' i 'limit' són Query Parameters, i com que 'cinc' no és un enter vàlid, Pydantic interromp la petició abans d'entrar a la funció i retorna HTTP 422 Unprocessable Entity amb un JSON que detalla l'error.",
            "FastAPI converteix la paraula 'cinc' en el número 5 automàticament.",
            "Retorna un error HTTP 500 Internal Server Error després d'executar tota la funció.",
            "Ignora el paràmetre limit i esborra el fitxer obres.xlsx.",
        ],
        "correcta": 0,
        "explicacion": "Segons les pàgines 6-8 i 12-15 de 'Desenvolupament Backend amb FastAPI.pdf' i el Problema 10 d''Exercicis FastAPI.pdf', Pydantic valida els tipus declarats i retorna automàticament HTTP 422 Unprocessable Entity si les dades no compleixen el model.",
    },
    {
        "bloque": "FastAPI · Seguretat CORS, OAuth2 i JWT",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 31-38) / Exercicis FastAPI.pdf (Problemes 4, 5 i 8)",
        "pregunta": "Respecte a la seguretat amb OAuth2 i tokens JWT (Header.Payload.Signature) a FastAPI, quina de les afirmacions següents és certa?",
        "opciones": [
            "El sistema és sense estat (Stateless) perquè el servidor valida el token recalculant la signatura HMAC-SHA256 amb la seva SECRET_KEY sense consultar la base de dades a cada petició; a més, mai s'ha de posar la contrasenya al Payload perquè està codificat en Base64Url, no encriptat.",
            "El Payload d'un JWT està encriptat militarment i és segur desar-hi la contrasenya en text pla.",
            "Si un atacant modifica el camp 'sub' d''alumne' a 'professor' sense conèixer la SECRET_KEY, FastAPI accepta el token com a vàlid.",
            "CORS serveix per encriptar els cables de xarxa en substitució d'HTTPS/TLS.",
        ],
        "correcta": 0,
        "explicacion": "A les pàgines 34-36 de 'Desenvolupament Backend amb FastAPI.pdf' es destaca que el Header i el Payload només estan codificats en Base64Url (qualsevol els pot descodificar a jwt.io) i que la integritat la garanteix la signatura HMAC-SHA256 amb SECRET_KEY.",
    },
    {
        "bloque": "FastAPI · Injecció de Dependències i Caching",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 40-46) / Exercicis FastAPI.pdf (Problemes 6, 7 i 9)",
        "pregunta": "Per què no podem passar directament un objecte UploadFile com a argument d'una funció decorada amb @lru_cache a Python, i com es resol al Problema 9?",
        "opciones": [
            "Perquè @lru_cache exigeix que tots els arguments siguin 'hashables' (immutables), i UploadFile no ho és; es resol llegint els bytes asíncronament, calculant-ne el resum criptogràfic hexadecimal SHA-256 (str) i passant aquest hash com a clau a la funció amb memòria cau.",
            "Perquè @lru_cache només accepta números enters més petits que 100.",
            "Perquè @lru_cache requereix tenir instal·lat un servidor Redis extern.",
            "Perquè UploadFile ja incorpora la seva pròpia xarxa neuronal interna.",
        ],
        "correcta": 0,
        "explicacion": "Segons el Problema 9 d''Exercicis FastAPI.pdf' i el capítol 7 dels apunts de FastAPI, @lru_cache indexa els resultats pels arguments rebuts, de manera que aquests han de ser hashables (com la cadena hexadecimal del SHA-256 de la imatge).",
    },
    {
        "bloque": "Unity i FastAPI · Comunicació HTTP",
        "fuente": "Connexio entre Unity i FastAPI.pdf (pàg. 1-14)",
        "pregunta": "Com gestiona Unity (C#) l'espera d'una petició HTTP cap a FastAPI sense congelar l'actualització dels fotogrames de l'escena 3D?",
        "opciones": [
            "Mitjançant una corutina (IEnumerator iniciada amb StartCoroutine i pausada amb 'yield return peticio.SendWebRequest()') o mitjançant 'async / await' amb el tipus Awaitable a Unity 6, comprovant després 'peticio.result == UnityWebRequest.Result.Success'.",
            "Posant una crida bloquejant dins del mètode Update() a cada fotograma sense utilitzar corutines.",
            "Important directament el fitxer main.py de FastAPI dins del compilador de C#.",
            "Confiant que qualsevol resposta amb codi HTTP 404 o 422 es converteix automàticament en un objecte DecisioRobot vàlid.",
        ],
        "correcta": 0,
        "explicacion": "Segons 'Connexio entre Unity i FastAPI.pdf' (pàg. 3-4 i 12-13), Unity pausa únicament la corutina (amb yield return) o el mètode async (amb await) al fil principal mentre l'escena continua actualitzant-se, i comprova peticio.result, responseCode i error abans de convertir el JSON amb JsonUtility.",
    },
]

bloques_disponibles = ["Tots els blocs"] + sorted(list({q["bloque"] for q in BANCO_PREGUNTAS}))
col_f1, col_f2 = st.columns([3, 1])
bloque_sel = col_f1.selectbox("Filtrar preguntes per bloc temàtic dels apunts", bloques_disponibles)

if bloque_sel == "Tots els blocs":
    preguntas_activas = BANCO_PREGUNTAS
else:
    preguntas_activas = [q for q in BANCO_PREGUNTAS if q["bloque"] == bloque_sel]

col_f2.metric("Preguntes actives", len(preguntas_activas))

with st.form("form_autoevaluacion"):
    respuestas = {}
    for idx, q in enumerate(preguntas_activas):
        st.markdown(
            f'<span class="upc-tag-blue">{q["bloque"]}</span> '
            f'<span class="upc-tag">Font: {q["fuente"]}</span>',
            unsafe_allow_html=True,
        )
        st.markdown(f"#### {idx + 1}. {q['pregunta']}")
        respuestas[idx] = st.radio(
            "Selecciona una opció:",
            q["opciones"],
            key=f"q_oficial_{idx}_{bloque_sel}",
            index=None,
            label_visibility="collapsed",
        )
        st.divider()

    evaluar = st.form_submit_button("Corregir qüestionari", use_container_width=True, type="primary")

if evaluar:
    aciertos = 0
    for idx, q in enumerate(preguntas_activas):
        eleccion = respuestas.get(idx)
        correcta_txt = q["opciones"][q["correcta"]]
        if eleccion is None:
            st.warning(
                f"**Pregunta {idx + 1} [Sense respondre]** — Resposta correcta: **{correcta_txt}**\n\n"
                f"*Referència ({q['fuente']})*: {q['explicacion']}"
            )
        elif eleccion == correcta_txt:
            aciertos += 1
            st.success(
                f"**Pregunta {idx + 1} [Correcta]** — {correcta_txt}\n\n"
                f"*Referència ({q['fuente']})*: {q['explicacion']}"
            )
        else:
            st.error(
                f"**Pregunta {idx + 1} [Incorrecta]** — Has marcat: *{eleccion}*\n\n"
                f"**Resposta correcta**: {correcta_txt}\n\n"
                f"*Referència ({q['fuente']})*: {q['explicacion']}"
            )

    nota = (aciertos / len(preguntas_activas)) * 10 if preguntas_activas else 0.0
    st.session_state["mejor_nota_quiz"] = max(st.session_state.get("mejor_nota_quiz", 0.0), nota)

    r1, r2, r3 = st.columns(3)
    r1.metric("Respostes correctes", f"{aciertos} / {len(preguntas_activas)}")
    r2.metric("Qualificació sobre 10", f"{nota:.1f} / 10")
    r3.metric("Millor nota a la sessió", f"{st.session_state['mejor_nota_quiz']:.1f} / 10")
