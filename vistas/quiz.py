import ast
import random
import re

import streamlit as st

from utils import avis_personalitzat, cabecera_universitaria, html_limpio, obtener_historial_estudiant

cabecera_universitaria(
    kicker="AVALUACIÓ ADAPTATIVA PER NIVELLS I LABORATORI D'ENTREGUES DE CODI",
    titulo="Autoavaluació Dinàmica i Reptes de Programació",
    subtitulo=(
        "Posa a prova el teu domini de l'assignatura amb dues eines complementàries: "
        "1) Qüestionaris classificats per ordre de dificultat que es renoven amb preguntes diferents a cada intent, "
        "i 2) Un avaluador interactiu de codi on pots programar la solució als reptes del curs i comprovar el resultat a l'instant."
    ),
)

hist = obtener_historial_estudiant()

# Banc ampliat de 24 preguntes extretes dels 8 PDFs oficials, classificades per dificultat
BANC_COMPLET = [
    # --- NIVELL 1: BÀSIC (8 preguntes) ---
    {
        "id": "B1",
        "dificultat": "Bàsic",
        "bloque": "Arquitectura del Projecte",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 1)",
        "pregunta": "En l'arquitectura client-servidor desacoblada del projecte, quin és el rol de Unity, FastAPI i Streamlit?",
        "opciones": [
            "Unity (C#) és el frontend interactiu 3D, FastAPI (Python) és el backend i motor d'IA, i Streamlit (Python) és el panell web de suport i proves.",
            "Unity executa el servidor de base de dades, FastAPI renderitza gràfics 3D i Streamlit compila codi C#.",
            "Tots tres s'executen dins del mateix fitxer Python sense comunicació de xarxa.",
            "FastAPI només serveix per substituir l'HTML dins del navegador web.",
        ],
        "correcta": 0,
        "explicacion": "La taula de la pàgina 1 defineix els tres blocs: 1) Entorn immersiu Unity (C#), 2) Servidor central FastAPI (Python) i 3) Panell de suport Streamlit (Python).",
    },
    {
        "id": "B2",
        "dificultat": "Bàsic",
        "bloque": "Fonaments de FastAPI",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 3-4)",
        "pregunta": "Quina adreça cal obrir al navegador per accedir a la documentació interactiva Swagger UI que FastAPI genera automàticament?",
        "opciones": [
            "http://127.0.0.1:8000/docs (o el port actiu seguit de /docs)",
            "http://127.0.0.1:8000/admin-panel",
            "http://127.0.0.1:8000/swagger.html",
            "FastAPI no genera documentació si no s'instal·la Apache.",
        ],
        "correcta": 0,
        "explicacion": "FastAPI integra Swagger UI automàticament a la ruta /docs i ReDoc a la ruta /redoc.",
    },
    {
        "id": "B3",
        "dificultat": "Bàsic",
        "bloque": "Fonaments de Streamlit",
        "fuente": "Streamlit (Python).pdf (pàg. 1, 4)",
        "pregunta": "Quin protocol utilitza internament el servidor Tornado d'Streamlit per mantenir un canal bidireccional obert amb el navegador?",
        "opciones": [
            "WebSockets",
            "FTP (File Transfer Protocol)",
            "SMTP",
            "SSH remot",
        ],
        "correcta": 0,
        "explicacion": "Segons la pàgina 4 d''Streamlit (Python).pdf', el servidor d'Streamlit es basa en Tornado i utilitza WebSockets per comunicar les accions de l'usuari i enviar actualitzacions.",
    },
    {
        "id": "B4",
        "dificultat": "Bàsic",
        "bloque": "Unity i FastAPI",
        "fuente": "Connexio entre Unity i FastAPI.pdf (pàg. 1-2)",
        "pregunta": "En l'adreça http://127.0.0.1:8000/estat, què indiquen 127.0.0.1, 8000 i /estat?",
        "opciones": [
            "127.0.0.1 és l'adreça del mateix ordinador (localhost), 8000 és el port on escolta el servidor i /estat és la ruta de l'operació.",
            "127.0.0.1 és la versió de Unity, 8000 és el nombre màxim d'usuaris i /estat és el nom del fitxer C#.",
            "127.0.0.1 és un servidor públic d'Internet i 8000 és el codi d'estat HTTP.",
            "/estat és la contrasenya d'accés al servidor.",
        ],
        "correcta": 0,
        "explicacion": "A les pàgines 1-2 de 'Connexio entre Unity i FastAPI.pdf' es desglossa l'URL: protocol http://, adreça local 127.0.0.1, port 8000 i ruta /estat.",
    },
    {
        "id": "B5",
        "dificultat": "Bàsic",
        "bloque": "Mètodes HTTP i CRUD",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 5-6)",
        "pregunta": "Quins quatre mètodes estàndard d'HTTP es corresponen amb les operacions CRUD (Create, Read, Update, Delete) a FastAPI?",
        "opciones": [
            "POST (Crear), GET (Llegir), PUT (Actualitzar) i DELETE (Eliminar)",
            "SEND, RECEIVE, CHANGE i ERASE",
            "SELECT, INSERT, UPDATE i DROP",
            "INIT, FETCH, PUSH i CLEAR",
        ],
        "correcta": 0,
        "explicacion": "A les pàgines 5-6 s'explica l'associació amb els decoradors @app.get(), @app.post(), @app.put() i @app.delete().",
    },
    {
        "id": "B6",
        "dificultat": "Bàsic",
        "bloque": "Streamlit · Disseny",
        "fuente": "Streamlit (Python).pdf (pàg. 46)",
        "pregunta": "Quina regla obligatòria té la instrucció st.set_page_config() dins d'un fitxer d'Streamlit?",
        "opciones": [
            "Ha de ser la primera comanda d'Streamlit que s'executi al fitxer, just després dels import.",
            "S'ha de posar sempre a l'última línia del fitxer Python.",
            "Només es pot cridar dins d'un bucle for.",
            "Només funciona si l'aplicació no té barra lateral.",
        ],
        "correcta": 0,
        "explicacion": "Segons la pàgina 46 d''Streamlit (Python).pdf', st.set_page_config() ha de ser la primera comanda d'Streamlit executada.",
    },
    {
        "id": "B7",
        "dificultat": "Bàsic",
        "bloque": "FastAPI · Excel i Pandas",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 21-22)",
        "pregunta": "Quina instrucció de Pandas transforma una taula carregada amb pd.read_excel() en una llista de diccionaris de Python?",
        "opciones": [
            "df.to_dict(orient='records')",
            "df.to_string_list()",
            "df.export_json_array()",
            "df.values_as_tuples()",
        ],
        "correcta": 0,
        "explicacion": "A la pàgina 22 s'explica que df.to_dict(orient='records') genera una llista de diccionaris [{'id': 1, 'titol': '...'}, ...] ideal per a FastAPI.",
    },
    {
        "id": "B8",
        "dificultat": "Bàsic",
        "bloque": "Streamlit · Formularis",
        "fuente": "Streamlit (Python).pdf (pàg. 11-14)",
        "pregunta": "Per a què serveix agrupar diversos controls d'entrada dins d'un bloc with st.form('nom'):?",
        "opciones": [
            "Per evitar que cada canvi individual en un control provoqui una reexecució del programa fins que l'usuari premi st.form_submit_button().",
            "Per encriptar les dades amb Bcrypt abans d'enviar-les.",
            "Per desar automàticament les dades en un fitxer Excel.",
            "Perquè la pàgina no utilitzi WebSockets.",
        ],
        "correcta": 0,
        "explicacion": "Segons el capítol 3.3 d''Streamlit (Python).pdf', el formulari reté els canvis al navegador fins que es confirma l'enviament conjunt.",
    },

    # --- NIVELL 2: INTERMEDI (8 preguntes) ---
    {
        "id": "I1",
        "dificultat": "Intermedi",
        "bloque": "Streamlit · Execució i Estat",
        "fuente": "Exercicis Streamlit.pdf (Problema 1 i 2) / Solucions Exercicis Streamlit.pdf",
        "pregunta": "En un comptador a Streamlit on st.write(st.session_state.peces) està situat ABANS del botó, què mostra la pantalla després del primer clic si NO fem servir callback?",
        "opciones": [
            "Mostra 0 durant el primer clic (tot i que al final de l'execució st.session_state.peces passa a valer 1), perquè st.write s'executa abans d'incrementar la variable.",
            "Mostra 1 immediatament perquè Streamlit actualitza els textos antics retroactivament.",
            "Mostra un error ValueError.",
            "Es queda sempre en 0 encara que facis 10 clics.",
        ],
        "correcta": 0,
        "explicacion": "És la Versió B del Problema 2 d'Streamlit: al primer clic primer mostra 0 i després suma 1; amb on_click=revisar (Versió C) el callback s'executa abans del rerun i ja mostra 1.",
    },
    {
        "id": "I2",
        "dificultat": "Intermedi",
        "bloque": "FastAPI · Path vs Query Parameters",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 6-8) / Exercicis FastAPI.pdf (Problema 10)",
        "pregunta": "En la crida GET /cataleg/Antoni%20Gaudí?any_minim=1880&limit=5, com distingeix FastAPI quin és Path Parameter i quins són Query Parameters?",
        "opciones": [
            "Compara els arguments de la funció Python amb la plantilla de la ruta: el que està entre claus {nom_autor} és Dynamic Path Parameter obligatori, i la resta que van després de '?' són Query Parameters.",
            "Tots els textos són Path Parameters i tots els números són Query Parameters.",
            "Cal configurar un fitxer XML extern per declarar cada paràmetre.",
            "FastAPI no permet combinar tots dos en una mateixa ruta.",
        ],
        "correcta": 0,
        "explicacion": "FastAPI inspecciona les claus {} de la ruta i els arguments amb valors per defecte de la funció de manera automàtica.",
    },
    {
        "id": "I3",
        "dificultat": "Intermedi",
        "bloque": "FastAPI · Validació Pydantic",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 12-15)",
        "pregunta": "Quin codi d'estat HTTP retorna FastAPI automàticament quan un client envia un text ('deu') en un camp que el model Pydantic BaseModel ha declarat com a float o int?",
        "opciones": [
            "HTTP 422 Unprocessable Entity, indicant al camp 'loc' la ubicació exacta de la dada invàlida.",
            "HTTP 200 OK amb el valor convertit a 0.",
            "HTTP 404 Not Found.",
            "HTTP 502 Bad Gateway.",
        ],
        "correcta": 0,
        "explicacion": "Pydantic intercepta la petició abans d'entrar a la funció de la ruta i retorna un JSON detallat amb codi 422 Unprocessable Entity.",
    },
    {
        "id": "I4",
        "dificultat": "Intermedi",
        "bloque": "Unity · Corutines i Cicle de Vida",
        "fuente": "Connexio entre Unity i FastAPI.pdf (pàg. 3-4, 10, 12)",
        "pregunta": "Per què en Unity iniciem la consulta HTTP a Start() dins d'una corutina amb 'yield return peticio.SendWebRequest()' en lloc de posar-la dins d'Update()?",
        "opciones": [
            "Perquè Update() s'executa a cada fotograma i acumularia desenes de peticions sense control abans que acabessin les anteriors; el yield return pausa només la corutina mentre l'escena continua actualitzant-se al fil principal.",
            "Perquè UnityWebRequest no compila dins del mètode Update().",
            "Perquè StartCoroutine crea una targeta gràfica virtual dedicada.",
            "Perquè les corutines executen el codi Python del backend dins de C#.",
        ],
        "correcta": 0,
        "explicacion": "Segons les pàgines 4, 10 i 12 de 'Connexio entre Unity i FastAPI.pdf', la corutina s'executa al fil principal i es pausa en el yield return sense bloquejar l'escena.",
    },
    {
        "id": "I5",
        "dificultat": "Intermedi",
        "bloque": "FastAPI · Persistència Excel",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 21-24) / Exercicis FastAPI.pdf (Problema 10.e)",
        "pregunta": "Què passaria al fitxer obres.xlsx després de 10 modificacions si oblidem posar index=False a df.to_excel(FITXER_EXCEL, index=False) i per què l'ID no pot ser la posició de la fila?",
        "opciones": [
            "Es crearien 10 columnes numèriques extra sobrants a l'Excel; i l'ID ha de ser invariant (max(ids)+1) perquè si s'esborra una fila amb DELETE tots els índexs de posició canviarien de cop.",
            "Pandas llançaria un error de sintaxi i no desaria el fitxer.",
            "L'arxiu Excel s'esborraria cada vegada que s'executa un GET.",
            "index=False només serveix per canviar el color de les cel·les.",
        ],
        "correcta": 0,
        "explicacion": "A les pàgines 21 i 23-24 s'explica que index=False evita crear columnes d'índex duplicades i que un ID de base de dades ha de ser invariant.",
    },
    {
        "id": "I6",
        "dificultat": "Intermedi",
        "bloque": "FastAPI · CORS i Mateix Origen",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 31-32) / Exercicis FastAPI.pdf (Problema 4)",
        "pregunta": "Quins tres paràmetres defineixen exactament un 'origen' web en la Same-Origin Policy dels navegadors, i quan cal configurar CORSMiddleware per a Unity?",
        "opciones": [
            "Protocol, domini (host) i port. Per a Unity només cal CORS si s'exporta per executar-se dins d'un navegador web (WebGL), no des de l'Editor o escriptori.",
            "Adreça MAC, sistema operatiu i navegador. Cal CORS sempre entre qualsevol programa.",
            "Nom d'usuari, contrasenya i token JWT.",
            "Idioma, zona horària i certificat SSL.",
        ],
        "correcta": 0,
        "explicacion": "Segons 'Connexio entre Unity i FastAPI.pdf' (pàg. 11) i el Problema 4 de FastAPI, un origen és protocol + servidor + port, i CORS és una política aplicada pels navegadors web.",
    },
    {
        "id": "I7",
        "dificultat": "Intermedi",
        "bloque": "Integració Streamlit + FastAPI",
        "fuente": "Integracio de Streamlit amb FastAPI.pdf (pàg. 17-19)",
        "pregunta": "Quan connectem Streamlit amb FastAPI i tots dos tenen memòria cau, què passa si fem obtenir_cataleg.clear() a Streamlit?",
        "opciones": [
            "S'esborra únicament la memòria cau d'aquella funció a Streamlit, però NO s'esborra la memòria cau del backend de FastAPI perquè són dos processos independents.",
            "S'esborren automàticament totes dues memòries cau a través d'HTTP.",
            "Es reinicia el servidor Uvicorn de FastAPI.",
            "S'esborra l'estat de sessió de tots els usuaris connectats.",
        ],
        "correcta": 0,
        "explicacion": "A la pàgina 18 d''Integracio de Streamlit amb FastAPI.pdf' es remarca que les dues memòries cau són independents i que tenir un TTL curt a Streamlit no garanteix dades noves si el backend conserva una còpia més antiga.",
    },
    {
        "id": "I8",
        "dificultat": "Intermedi",
        "bloque": "FastAPI · Modularització",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 48-50)",
        "pregunta": "Quina classe de FastAPI permet dividir les rutes en fitxers separats per temàtica (com routers/obres.py) i quina funció les connecta al fitxer main.py?",
        "opciones": [
            "La classe APIRouter(prefix='/obres', tags=[...]) i la instrucció app.include_router(router_obres).",
            "La classe SubApp() i la instrucció app.merge().",
            "El decorador @st.fragment i la funció st.navigation().",
            "La classe CORSMiddleware i app.add_middleware().",
        ],
        "correcta": 0,
        "explicacion": "Al capítol 8 (pàg. 48-50) s'explica l'ús d'APIRouter amb prefix i tags i el seu registre amb app.include_router().",
    },

    # --- NIVELL 3: AVANÇAT (8 preguntes) ---
    {
        "id": "A1",
        "dificultat": "Avançat",
        "bloque": "FastAPI · Event Loop i Concurrència",
        "fuente": "Exercicis FastAPI.pdf (Problema 1) / Desenvolupament Backend amb FastAPI.pdf (pàg. 18-20)",
        "pregunta": "En un endpoint declarat amb 'async def', un desenvolupador crida dues funcions que fan 'time.sleep(2.0)'. Per què triga 4 segons i què experimenta un segon client que demani qualsevol altra ruta mentrestant?",
        "opciones": [
            "Perquè time.sleep(2.0) és síncron i congela completament l'Event Loop d'Uvicorn: el segon client queda totalment bloquejat fent cua fins que acabin els 4 segons. Cal usar await asyncio.sleep(2.0) i asyncio.gather().",
            "El primer client triga 4 segons però el segon client és atès immediatament perquè async def crea un procés nou per a cada línia.",
            "Uvicorn cancel·la la petició als 2 segons per timeout per defecte.",
            "Només es bloqueja la ruta actual, però la resta d'endpoints continuen responent en 0 ms.",
        ],
        "correcta": 0,
        "explicacion": "Com s'analitza al Problema 1 de FastAPI i a la pàgina 19 dels apunts, bloquejar l'Event Loop amb time.sleep() paralitza l'atenció a qualsevol altre client concurrent.",
    },
    {
        "id": "A2",
        "dificultat": "Avançat",
        "bloque": "Streamlit · Seguretat de Memòria Cau",
        "fuente": "Exercicis Streamlit.pdf (Problema 4) / Solucions Exercicis Streamlit.pdf (pàg. 3)",
        "pregunta": "En la funció '@st.cache_data def obtenir_nomina(_treballador_id):', per què el segon treballador que entra veu la nòmina del primer treballador, i per què 'rebre una còpia' no ho evita?",
        "opciones": [
            "Perquè el prefix '_' a '_treballador_id' indica a Streamlit que NO inclogui aquest argument a la signatura (hash) de la cache. @st.cache_data retorna una còpia per evitar mutar l'original guardat, però com que la clau és la mateixa, retorna a tothom una còpia de la primera nòmina.",
            "Perquè @st.cache_data comparteix la mateixa referència en memòria sense fer còpies.",
            "Perquè falta posar @st.cache_resource en lloc de @st.cache_data.",
            "Perquè les variables amb guió baix s'esborren en acabar la funció.",
        ],
        "correcta": 0,
        "explicacion": "Segons la Solució 4 d''Solucions Exercicis Streamlit.pdf', rebre una còpia evita modificar l'original guardat, però no garanteix que l'original escollit pertanyi a l'usuari correcte si l'identificador s'exclou de la clau amb '_'.",
    },
    {
        "id": "A3",
        "dificultat": "Avançat",
        "bloque": "FastAPI · UploadFile i Gestió de RAM",
        "fuente": "Exercicis FastAPI.pdf (Problema 2) / Desenvolupament Backend amb FastAPI.pdf (pàg. 28)",
        "pregunta": "Quina penalització té enviar una fotografia en Base64 dins d'un JSON i com evita la classe UploadFile de FastAPI que desenes de pujades simultànies provoquin un Out of Memory a la RAM?",
        "opciones": [
            "Base64 incrementa la mida un ~33% i penalitza la CPU. UploadFile utilitza un fitxer temporal híbrid (SpooledTemporaryFile) que manté els bytes a la memòria RAM només fins a un llindar d'1 MB i bolca automàticament l'excedent al disc dur.",
            "Base64 duplica la mida un 200% i UploadFile guarda sempre tota la imatge a la memòria cau de la GPU.",
            "UploadFile rebutja qualsevol fitxer superior a 1 MB amb un error HTTP 413 automàtic.",
            "UploadFile converteix els bytes a format Parquet abans de llegir-los.",
        ],
        "correcta": 0,
        "explicacion": "A la pàgina 28 dels apunts de FastAPI i al Problema 2 s'explica el funcionament híbrid RAM/disc d'UploadFile amb el llindar per defecte d'1 MB.",
    },
    {
        "id": "A4",
        "dificultat": "Avançat",
        "bloque": "FastAPI · Criptografia JWT i OAuth2",
        "fuente": "Exercicis FastAPI.pdf (Problemes 5 i 8) / Desenvolupament Backend amb FastAPI.pdf (pàg. 34-38)",
        "pregunta": "Si un atacant intercepta un token JWT vàlid i modifica el camp 'sub' del Payload d''alumne' a 'professor' sense modificar la Signature, com detecta el frau FastAPI en un sistema Stateless?",
        "opciones": [
            "El servidor agafa el Header i el Payload rebuts, recalcula el resum HMAC-SHA256 utilitzant la seva SECRET_KEY privada i comprova que no coincideix matemàticament amb la Signature del token, rebutjant-lo amb HTTP 401 Unauthorized sense consultar la base de dades.",
            "El servidor consulta la taula de tokens actius a l'arxiu obres.xlsx i veu que no hi és.",
            "El servidor desencripta la Signature amb la clau pública del navegador.",
            "No el pot detectar perquè el sistema és Stateless i no recorda qui ha iniciat sessió.",
        ],
        "correcta": 0,
        "explicacion": "Segons la pàgina 35-36 dels apunts de FastAPI i el Problema 8, Signature = HMAC-SHA256(Base64(Header) + '.' + Base64(Payload), SECRET_KEY). Qualsevol alteració del Payload invalida la signatura.",
    },
    {
        "id": "A5",
        "dificultat": "Avançat",
        "bloque": "FastAPI · Injecció de Dependències",
        "fuente": "Desenvolupament Backend amb FastAPI.pdf (pàg. 40-42) / Exercicis FastAPI.pdf (Problema 7)",
        "pregunta": "Quines són les 4 fases exactes que executa internament el motor de FastAPI quan una ruta declara un argument amb 'Depends(funcio_auxiliar)'?",
        "opciones": [
            "1) Detecció i resolució prèvia, 2) Extracció i transformació, 3) Injecció directa a l'argument, i 4) Barrera de seguretat (si llança raise HTTPException, talla la petició abans d'executar l'endpoint).",
            "1) Compilació C#, 2) Serialització Base64, 3) Escriptura a l'Excel, i 4) Tancament del servidor.",
            "1) Creació d'un fil de treball, 2) Consulta a Redis, 3) Renderitzat HTML, i 4) Enviament de Cookie.",
            "Depends s'executa després que l'endpoint ja hagi retornat la resposta JSON al client.",
        ],
        "correcta": 0,
        "explicacion": "A la pàgina 41 de 'Desenvolupament Backend amb FastAPI.pdf' es detallen exactament aquestes 4 fases del cicle de vida de Depends.",
    },
    {
        "id": "A6",
        "dificultat": "Avançat",
        "bloque": "FastAPI · Caching d'Inferència IA",
        "fuente": "Exercicis FastAPI.pdf (Problema 9) / Desenvolupament Backend amb FastAPI.pdf (pàg. 43-47)",
        "pregunta": "Per què no es pot passar un objecte UploadFile ni una llista com a argument d'una funció amb @lru_cache, i què fa el 'yield' dins de la funció 'lifespan' amb @asynccontextmanager?",
        "opciones": [
            "Perquè @lru_cache exigeix arguments hashables (immutables), per això es calcula el hash SHA-256 (str) dels bytes de la foto. I a lifespan, el 'yield' separa el codi d'arrencada del servidor (abans del yield) del codi de tancament i neteja (després del yield).",
            "Perquè @lru_cache només funciona amb bases de dades SQL, i el yield serveix per pausar corutines de Unity.",
            "Perquè UploadFile ja té memòria cau pròpia, i el yield reinicia Uvicorn cada 60 segons.",
            "Perquè els arguments de @lru_cache han de ser sempre llistes mutables.",
        ],
        "correcta": 0,
        "explicacion": "Combina el Problema 9 d''Exercicis FastAPI.pdf' (objectes hashables i SHA-256) amb les pàgines 46-47 dels apunts de FastAPI (funció lifespan amb yield).",
    },
    {
        "id": "A7",
        "dificultat": "Avançat",
        "bloque": "Streamlit · Fragments i Cicle de Vida",
        "fuente": "Exercicis Streamlit.pdf (Problema 6 i 9) / Solucions Exercicis Streamlit.pdf (pàg. 4-6)",
        "pregunta": "En un programa amb un formulari i una funció decorada amb @st.fragment, què s'executa quan l'usuari prem un botó que és DINS del fragment, i per què posar @st.cache_data a consultar_model() NO dóna memòria conversacional a un xatbot?",
        "opciones": [
            "En prémer el botó del fragment només es reexecuta la funció del fragment (sense incrementar els comptadors generals ni enviar el formulari). I @st.cache_data no dóna memòria al xatbot perquè el model només rep el que viatja a 'messages'; cal enviar l'historial guardat a st.session_state.",
            "El botó del fragment envia automàticament tots els formularis de la pàgina, i @st.cache_data sí que guarda tot el context conversacional dins del model.",
            "Els fragments s'executen en un servidor separat i no poden llegir st.session_state.",
            "Canviar un número dins d'un st.form sense prémer el botó d'enviament provoca l'execució immediata del fragment.",
        ],
        "correcta": 0,
        "explicacion": "Segons les Solucions 6 i 9 d''Solucions Exercicis Streamlit.pdf', una acció dins d'un @st.fragment reexecuta només el fragment, i la memòria d'un LLM depèn de l'historial enviat a 'messages'.",
    },
    {
        "id": "A8",
        "dificultat": "Avançat",
        "bloque": "Unity 6 · Async, Awaitable i Fils",
        "fuente": "Connexio entre Unity i FastAPI.pdf (pàg. 12-14)",
        "pregunta": "A Unity 6, quina diferència hi ha entre fer 'await peticio.SendWebRequest()' i fer 'await Awaitable.BackgroundThreadAsync()', i què cal fer abans de modificar un objecte de l'escena?",
        "opciones": [
            "'await peticio.SendWebRequest()' espera la xarxa sense bloquejar ni canviar de fil (continua al fil principal), mentre que 'Awaitable.BackgroundThreadAsync()' mou explícitament un càlcul pesat de CPU a un fil de treball; abans de tocar l'escena o mostrar el resultat cal tornar al fil principal amb 'await Awaitable.MainThreadAsync()'.",
            "La paraula clau 'await' sempre crea un fil de treball nou al processador automàticament.",
            "Des d'un fil de treball de Unity es poden modificar directament els GameObjects de l'escena sense tornar al fil principal.",
            "Els mètodes async Awaitable s'han d'iniciar obligatòriament amb StartCoroutine().",
        ],
        "correcta": 0,
        "explicacion": "A les pàgines 13-14 de 'Connexio entre Unity i FastAPI.pdf' s'explica que el canvi de fil no el provoca await per si sol sinó BackgroundThreadAsync(), i que cal MainThreadAsync() per tornar al fil principal.",
    },
]


@st.dialog("Resultat Oficial del Qüestionari", width="large")
def modal_resultat_test(aciertos, total, nota, dificultat, detall_respostes):
    tag_color = "upc-tag-green" if nota >= 7 else ("upc-tag-amber" if nota >= 5 else "upc-tag")
    st.markdown(
        html_limpio(
            f"""
            <div style="margin-bottom:0.8rem;">
            <span class="upc-tag-blue">NIVELL: {dificultat.upper()}</span>
            <span class="{tag_color}">QUALIFICACIÓ: {nota:.1f} / 10</span>
            <span class="upc-tag">ENCERTS: {aciertos} DE {total}</span>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )
    if nota >= 8:
        avis_personalitzat("exit", "Excel·lent domini del nivell", "Has respost amb gran precisió. Pots passar al següent nivell de dificultat o generar una tanda amb preguntes noves.")
    elif nota >= 5:
        avis_personalitzat("info", "Aprovat — Bon progrés", "Revisa les explicacions de les preguntes fallades i prem «Generar nou qüestionari» per practicar amb preguntes diferents.")
    else:
        avis_personalitzat("alerta", "Cal repassar els conceptes", "Et recomanem consultar la Guia Ràpida de Codi o preguntar els dubtes a l'Assistent IA abans del següent intent.")

    with st.expander("Veure resum detallat de la correcció", expanded=True):
        for item in detall_respostes:
            st.markdown(item)


tab_quiz, tab_codi = st.tabs([
    "1. Qüestionari Dinàmic per Nivell de Dificultat (Preguntes Rotatives)",
    "2. Laboratori de Reptes de Codi en Viu (Escriu i Avalua el teu Codi)",
])

with tab_quiz:
    col_cfg1, col_cfg2, col_cfg3, col_cfg4 = st.columns([1.8, 1.4, 1.3, 1.5], vertical_alignment="bottom")

    nivell_sel = col_cfg1.segmented_control(
        "Selecciona el nivell de dificultat:",
        options=["Bàsic", "Intermedi", "Avançat", "Mixt (Tots)"],
        default="Bàsic",
    )
    if not nivell_sel:
        nivell_sel = "Bàsic"

    num_preg = col_cfg2.selectbox("Preguntes per tanda", [4, 6, 8], index=0)

    if "llavor_quiz" not in st.session_state:
        st.session_state["llavor_quiz"] = 101
    if "preguntes_vistes" not in st.session_state:
        st.session_state["preguntes_vistes"] = set()

    if col_cfg3.button("Nou qüestionari (Preguntes diferents)", use_container_width=True, type="primary"):
        st.session_state["llavor_quiz"] += 1
        st.toast("S'ha generat un nou qüestionari amb preguntes diferents.")
        st.rerun()

    col_cfg4.metric("Tanda actual", f"Intent #{st.session_state['llavor_quiz'] - 100}", f"Rècord: {hist['millor_nota_test']:.1f}/10")

    # Filtrar banc segons dificultat
    if nivell_sel == "Mixt (Tots)":
        disponibles = BANC_COMPLET[:]
    else:
        disponibles = [q for q in BANC_COMPLET if q["dificultat"] == nivell_sel]

    # Prioritzar preguntes que encara no hagin sortit en tandes recents
    no_vistes = [q for q in disponibles if q["id"] not in st.session_state["preguntes_vistes"]]
    ja_vistes = [q for q in disponibles if q["id"] in st.session_state["preguntes_vistes"]]

    rng = random.Random(st.session_state["llavor_quiz"])
    rng.shuffle(no_vistes)
    rng.shuffle(ja_vistes)

    seleccionades = (no_vistes + ja_vistes)[: min(num_preg, len(disponibles))]

    with st.form(f"form_quiz_dinamic_{st.session_state['llavor_quiz']}_{nivell_sel}"):
        respostes_usuari = {}
        for idx, q in enumerate(seleccionades):
            dif_cls = (
                "upc-tag-green"
                if q["dificultat"] == "Bàsic"
                else ("upc-tag-blue" if q["dificultat"] == "Intermedi" else "upc-tag-amber")
            )
            st.markdown(
                html_limpio(
                    f"""
                    <div>
                    <span class="{dif_cls}">DIFICULTAT: {q['dificultat'].upper()}</span>
                    <span class="upc-tag-blue">{q['bloque']}</span>
                    <span class="upc-tag">Font: {q['fuente']}</span>
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )
            st.markdown(f"#### {idx + 1}. {q['pregunta']}")
            respostes_usuari[idx] = st.radio(
                "Tria la resposta correcta:",
                q["opciones"],
                key=f"q_rot_{st.session_state['llavor_quiz']}_{q['id']}",
                index=None,
                label_visibility="collapsed",
            )
            st.divider()

        c_sub1, c_sub2 = st.columns([3, 1])
        enviar_test = c_sub1.form_submit_button("Corregir i Avaluar Qüestionari", use_container_width=True, type="primary")
        obrir_popup = c_sub2.checkbox("Obrir resum en finestra emergent", value=True)

    if enviar_test:
        aciertos = 0
        detall_llista = []
        for idx, q in enumerate(seleccionades):
            st.session_state["preguntes_vistes"].add(q["id"])
            if len(st.session_state["preguntes_vistes"]) >= len(disponibles):
                st.session_state["preguntes_vistes"] = set()

            eleccion = respostes_usuari.get(idx)
            correcta_txt = q["opciones"][q["correcta"]]
            if eleccion == correcta_txt:
                aciertos += 1
                msg = f"**Pregunta {idx + 1} [CORRECTA]** — {correcta_txt}  \n*Explicació ({q['fuente']})*: {q['explicacion']}"
                avis_personalitzat("exit", f"Pregunta {idx + 1}: Correcta", f"{correcta_txt}<br><small><em>{q['fuente']}</em>: {q['explicacion']}</small>")
            elif eleccion is None:
                msg = f"**Pregunta {idx + 1} [SENSE RESPONDRE]** — La correcta era: **{correcta_txt}**  \n*Explicació ({q['fuente']})*: {q['explicacion']}"
                avis_personalitzat("alerta", f"Pregunta {idx + 1}: Sense respondre", f"Resposta correcta: <strong>{correcta_txt}</strong><br><small>{q['explicacion']}</small>")
            else:
                msg = f"**Pregunta {idx + 1} [INCORRECTA]** — Has marcat *{eleccion}*. La correcta és: **{correcta_txt}**  \n*Explicació ({q['fuente']})*: {q['explicacion']}"
                avis_personalitzat("error", f"Pregunta {idx + 1}: Incorrecta", f"Has marcat: <em>{eleccion}</em>.<br>Resposta correcta: <strong>{correcta_txt}</strong><br><small>{q['explicacion']}</small>")
            detall_llista.append(msg)

        nota = (aciertos / len(seleccionades)) * 10 if seleccionades else 0.0
        hist["tests_completats"] += 1
        hist["millor_nota_test"] = max(hist["millor_nota_test"], nota)

        if obrir_popup:
            modal_resultat_test(aciertos, len(seleccionades), nota, nivell_sel, detall_llista)


with tab_codi:
    st.subheader("Simulador d'Entregues de Codi (Auto-Avaluador Pràctic)")
    st.caption(
        "Selecciona un dels 4 reptes oficials dels exercicis, escriu o completa el codi Python i prem "
        "«Executar i Verificar Codi». El simulador comprovarà la sintaxi i validarà si compleix tots els requisits."
    )

    REPTES_CODI = {
        "repte_1": {
            "titol": "Repte 1 (Bàsic · Streamlit): Comptador amb st.session_state i Callback",
            "dificultat": "Bàsic",
            "font": "Exercicis Streamlit.pdf (Problema 2, Versió C)",
            "enunciat": (
                "Programa l'estructura del comptador de peces revisades (Versió C del Problema 2):\n"
                "1. Inicialitza la clau `'peces'` a `st.session_state` amb el valor `0` si encara no hi existeix.\n"
                "2. Defineix una funció de callback anomenada `revisar()` que incrementi `st.session_state.peces` en `1`.\n"
                "3. Crea un `st.button` que assigni el callback mitjançant el paràmetre `on_click=revisar` (sense parèntesis!)."
            ),
            "plantilla": (
                "import streamlit as st\n\n"
                "# 1. Inicialitza 'peces' a st.session_state si no existeix\n"
                "if \"peces\" not in st.session_state:\n"
                "    st.session_state.peces = 0\n\n"
                "# 2. Defineix la funció callback revisar()\n"
                "def revisar():\n"
                "    # Incrementa st.session_state.peces en 1\n"
                "    pass\n\n"
                "# 3. Crea el botó amb on_click=revisar i mostra el valor\n"
                "st.button(\"Revisar una peça\")\n"
                "st.write(\"Peces revisades:\", st.session_state.peces)\n"
            ),
            "solucio": (
                "import streamlit as st\n\n"
                "if \"peces\" not in st.session_state:\n"
                "    st.session_state.peces = 0\n\n"
                "def revisar():\n"
                "    st.session_state.peces += 1\n\n"
                "st.button(\"Revisar una peça\", on_click=revisar)\n"
                "st.write(\"Peces revisades:\", st.session_state.peces)\n"
            ),
            "checks": [
                ("Inicialització de `session_state`", lambda c: "session_state" in c and "peces" in c and "= 0" in c),
                ("Definició de la funció `def revisar():`", lambda c: "def revisar(" in c and ("+= 1" in c or "+ 1" in c)),
                ("Ús correcte de `on_click=revisar` sense parèntesis", lambda c: "on_click=revisar" in c.replace(" ", "") and "on_click=revisar()" not in c.replace(" ", "")),
            ],
        },
        "repte_2": {
            "titol": "Repte 2 (Intermedi · FastAPI): Model Pydantic ObraEntrada amb Field",
            "dificultat": "Intermedi",
            "font": "Exercicis FastAPI.pdf (Problema 3)",
            "enunciat": (
                "Defineix amb Pydantic la classe `ObraEntrada` que hereti de `BaseModel` aplicant les restriccions del Problema 3:\n"
                "1. `titol`: `str` obligatori amb longitud mínima de 3 i màxima de 100 (`min_length=3`, `max_length=100`).\n"
                "2. `autor`: `str` obligatori amb longitud mínima de 2 caràcters (`min_length=2`).\n"
                "3. `any`: `int` obligatori amb valor mínim 0 i màxim 2026 (`ge=0`, `le=2026`)."
            ),
            "plantilla": (
                "from pydantic import BaseModel, Field\n\n"
                "class ObraEntrada(BaseModel):\n"
                "    # Defineix els camps titol, autor i any amb Field(...)\n"
                "    titol: str = Field(..., min_length=3)\n"
                "    autor: str = \"\"\n"
                "    any: int = 0\n"
            ),
            "solucio": (
                "from pydantic import BaseModel, Field\n\n"
                "class ObraEntrada(BaseModel):\n"
                "    titol: str = Field(..., min_length=3, max_length=100)\n"
                "    autor: str = Field(..., min_length=2)\n"
                "    any: int = Field(..., ge=0, le=2026)\n"
            ),
            "checks": [
                ("Classe `ObraEntrada(BaseModel)` declarada", lambda c: "class ObraEntrada(BaseModel):" in c),
                ("Restriccions de `titol` (`min_length=3`, `max_length=100`)", lambda c: "min_length=3" in c.replace(" ", "") and "max_length=100" in c.replace(" ", "")),
                ("Restricció d'`autor` (`min_length=2`)", lambda c: "min_length=2" in c.replace(" ", "")),
                ("Restriccions numèriques d'`any` (`ge=0`, `le=2026`)", lambda c: "ge=0" in c.replace(" ", "") and "le=2026" in c.replace(" ", "")),
            ],
        },
        "repte_3": {
            "titol": "Repte 3 (Avançat · FastAPI): Telemetria Asíncrona en 2 segons amb asyncio.gather",
            "dificultat": "Avançat",
            "font": "Exercicis FastAPI.pdf (Problema 1.2)",
            "enunciat": (
                "Reescriu l'endpoint `/telemetria-optima/{id_sensor}` del Problema 1 perquè el temps total de les dues consultes sigui de **2 segons** i no bloquegi l'Event Loop:\n"
                "1. Substitueix `time.sleep(2.0)` per `await asyncio.sleep(2.0)` dins de funcions `async def`.\n"
                "2. Llança totes dues consultes en paral·lel utilitzant `await asyncio.gather(...)`."
            ),
            "plantilla": (
                "import asyncio\n"
                "from fastapi import FastAPI\n\n"
                "app = FastAPI()\n\n"
                "async def consultar_sensor_a(id_sensor: int):\n"
                "    # Substitueix per espera asíncrona no bloquejant de 2 segons\n"
                "    await asyncio.sleep(2.0)\n"
                "    return {\"sensor\": id_sensor, \"pressio\": 101.3}\n\n"
                "async def consultar_sensor_b(id_sensor: int):\n"
                "    await asyncio.sleep(2.0)\n"
                "    return {\"sensor\": id_sensor, \"temperatura\": 24.5}\n\n"
                "@app.get(\"/telemetria-optima/{id_sensor}\")\n"
                "async def obtenir_telemetria(id_sensor: int):\n"
                "    # Executa consultar_sensor_a i consultar_sensor_b concurrentment amb asyncio.gather\n"
                "    pass\n"
            ),
            "solucio": (
                "import asyncio\n"
                "from fastapi import FastAPI\n\n"
                "app = FastAPI()\n\n"
                "async def consultar_sensor_a(id_sensor: int):\n"
                "    await asyncio.sleep(2.0)\n"
                "    return {\"sensor\": id_sensor, \"pressio\": 101.3}\n\n"
                "async def consultar_sensor_b(id_sensor: int):\n"
                "    await asyncio.sleep(2.0)\n"
                "    return {\"sensor\": id_sensor, \"temperatura\": 24.5}\n\n"
                "@app.get(\"/telemetria-optima/{id_sensor}\")\n"
                "async def obtenir_telemetria(id_sensor: int):\n"
                "    dada_a, dada_b = await asyncio.gather(\n"
                "        consultar_sensor_a(id_sensor),\n"
                "        consultar_sensor_b(id_sensor),\n"
                "    )\n"
                "    return {\"a\": dada_a, \"b\": dada_b, \"temps_total\": 2.0}\n"
            ),
            "checks": [
                ("Ús de `await asyncio.sleep` (sense `time.sleep`)", lambda c: "await asyncio.sleep" in c and "time.sleep" not in c),
                ("Execució concurrent amb `await asyncio.gather(...)`", lambda c: "await asyncio.gather(" in c),
                ("Ruta `@app.get(\"/telemetria-optima/{id_sensor}\")` amb `async def`", lambda c: "/telemetria-optima/{id_sensor}" in c and "async def obtenir_telemetria" in c),
            ],
        },
        "repte_4": {
            "titol": "Repte 4 (Avançat · FastAPI + IA): Memòria Cau @lru_cache amb Hash SHA-256",
            "dificultat": "Avançat",
            "font": "Exercicis FastAPI.pdf (Problema 9.2)",
            "enunciat": (
                "Implementa el sistema d'inferència d'IA amb memòria cau sobre imatges del Problema 9:\n"
                "1. Decora `predir_monument_amb_cache(hash_imatge: str)` amb `@lru_cache(maxsize=64)`.\n"
                "2. A l'endpoint `POST /inferencia-intel·ligent`, llegeix els bytes amb `await image.read()`, calcula el resum hexadecimal amb `hashlib.sha256(contents).hexdigest()` i passa'l a la funció."
            ),
            "plantilla": (
                "import hashlib\n"
                "from functools import lru_cache\n"
                "from fastapi import FastAPI, UploadFile, File\n\n"
                "app = FastAPI()\n\n"
                "# 1. Afegeix el decorador @lru_cache(maxsize=64)\n"
                "def predir_monument_amb_cache(hash_imatge: str):\n"
                "    return \"Sagrada Família\"\n\n"
                "@app.post(\"/inferencia-intel·ligent\")\n"
                "async def inferencia(image: UploadFile = File(...)):\n"
                "    contents = await image.read()\n"
                "    # 2. Calcula el hash SHA-256 hexadecimal i crida predir_monument_amb_cache\n"
                "    pass\n"
            ),
            "solucio": (
                "import hashlib\n"
                "from functools import lru_cache\n"
                "from fastapi import FastAPI, UploadFile, File\n\n"
                "app = FastAPI()\n\n"
                "@lru_cache(maxsize=64)\n"
                "def predir_monument_amb_cache(hash_imatge: str):\n"
                "    return \"Sagrada Família\"\n\n"
                "@app.post(\"/inferencia-intel·ligent\")\n"
                "async def inferencia(image: UploadFile = File(...)):\n"
                "    contents = await image.read()\n"
                "    hash_hex = hashlib.sha256(contents).hexdigest()\n"
                "    resultat = predir_monument_amb_cache(hash_hex)\n"
                "    return {\"hash\": hash_hex, \"monument\": resultat}\n"
            ),
            "checks": [
                ("Decorador `@lru_cache(maxsize=64)` aplicat", lambda c: "@lru_cache(maxsize=64)" in c.replace(" ", "")),
                ("Lectura asíncrona `await image.read()`", lambda c: "await image.read()" in c),
                ("Càlcul criptogràfic `hashlib.sha256(...).hexdigest()`", lambda c: "sha256(" in c and ".hexdigest()" in c),
                ("Invocació de `predir_monument_amb_cache(...)`", lambda c: "predir_monument_amb_cache(" in c),
            ],
        },
    }

    clau_repte = st.selectbox(
        "Selecciona el repte de programació a resoldre:",
        list(REPTES_CODI.keys()),
        format_func=lambda k: REPTES_CODI[k]["titol"],
    )
    repte = REPTES_CODI[clau_repte]

    with st.container(border=True):
        st.markdown(
            html_limpio(
                f"""
                <div>
                <span class="upc-tag-blue">DIFICULTAT: {repte['dificultat'].upper()}</span>
                <span class="upc-tag">Font oficial: {repte['font']}</span>
                </div>
                """
            ),
            unsafe_allow_html=True,
        )
        st.markdown(f"#### {repte['titol']}")
        st.markdown(repte["enunciat"])

        key_editor = f"editor_{clau_repte}"
        if key_editor not in st.session_state:
            st.session_state[key_editor] = repte["plantilla"]

        b_ed1, b_ed2, _ = st.columns([1.4, 1.4, 3])
        if b_ed1.button("Restaurar plantilla inicial", key=f"rst_{clau_repte}", use_container_width=True):
            st.session_state[key_editor] = repte["plantilla"]
            st.rerun()
        if b_ed2.button("Carregar solució de referència", key=f"sol_{clau_repte}", use_container_width=True):
            st.session_state[key_editor] = repte["solucio"]
            st.rerun()

        codi_usuari = st.text_area(
            "Editor de Codi Python (escriu la teva solució):",
            value=st.session_state[key_editor],
            height=280,
            key=f"ta_{clau_repte}",
        )
        st.session_state[key_editor] = codi_usuari

        executar = st.button("Executar i Verificar Codi al Simulador", type="primary", use_container_width=True)

        if executar:
            # 1. Comprovació de sintaxi Python real amb ast.parse
            try:
                ast.parse(codi_usuari)
                sintaxi_ok = True
                err_sintaxi = ""
            except SyntaxError as e:
                sintaxi_ok = False
                err_sintaxi = f"Línia {e.lineno}: {e.msg}"

            if not sintaxi_ok:
                avis_personalitzat("error", "Error de Sintaxi Python", f"El teu codi té un error de sintaxi a la <strong>{err_sintaxi}</strong>. Corregeix-lo i torna a provar.")
            else:
                superats = 0
                st.markdown("##### Resultat dels Tests Unitaris de l'Auto-Avaluador:")
                for nom_chk, fn_chk in repte["checks"]:
                    ok = False
                    try:
                        ok = bool(fn_chk(codi_usuari))
                    except Exception:
                        ok = False
                    if ok:
                        superats += 1
                        st.markdown(f"- <span class='upc-tag-green'>PASS</span> **{nom_chk}**", unsafe_allow_html=True)
                    else:
                        st.markdown(f"- <span class='upc-tag-amber'>PENDENT</span> **{nom_chk}**", unsafe_allow_html=True)

                if superats == len(repte["checks"]):
                    hist["reptes_codi_superats"].add(clau_repte)
                    st.toast(f"Repte superat i registrat al teu expedient: {repte['titol']}")
                    avis_personalitzat(
                        "exit",
                        "Repte Superat al 100% — Simulació d'Execució Correcta",
                        "Tots els tests unitaris i comprovacions d'arquitectura han passat amb èxit. S'ha registrat al teu expedient («El Meu Recorregut»).",
                    )
                else:
                    avis_personalitzat(
                        "alerta",
                        f"S'han superat {superats} de {len(repte['checks'])} requisits",
                        "La sintaxi Python és vàlida, però encara falta completar algun dels requisits marcats com a PENDENT.",
                    )
