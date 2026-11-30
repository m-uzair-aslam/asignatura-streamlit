import base64
import hashlib
import hmac
import json
from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st

from utils import avis_personalitzat, cabecera_universitaria, html_limpio, obtener_historial_estudiant

cabecera_universitaria(
    kicker="LABORATORI D'ENGINYERIA BACKEND I ARQUITECTURA CLIENT-SERVIDOR",
    titulo="Simulador Interactiu del Backend Complet",
    subtitulo=(
        "Explora visualment i pas a pas què passa dins del servidor FastAPI quan rep peticions des de Unity o Streamlit: "
        "cicle complet de 7 etapes (des de la captura 3D fins a l'Excel), consola Swagger UI en viu, inspector de seguretat "
        "OAuth2 + JWT + Bcrypt, comunicació amb el robot de Unity i benchmark d'asincronia."
    ),
)

hist = obtener_historial_estudiant()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1. Cicle Complet en 7 Passos (Unity -> FastAPI -> IA -> Excel)",
    "2. Consola Swagger UI en Viu (CRUD /obres + Pydantic)",
    "3. Laboratori de Seguretat: OAuth2, Token JWT i Bcrypt",
    "4. Client Unity C# <-> FastAPI (/robot/decisio)",
    "5. Benchmark Event Loop: Síncron vs Asíncron + Cache SHA-256",
])

# ---------------------------------------------------------------------------
# TAB 1: CICLE DE VIDA DE 7 PASSOS (Pàg. 1 i 39-40 de Desenvolupament Backend)
# ---------------------------------------------------------------------------
with tab1:
    st.subheader("Traça Pas a Pas d'una Petició Real: Captura a Unity -> Inferència IA -> Resposta 3D")
    st.caption("Basat en l'arquitectura de 7 passos de 'Desenvolupament Backend amb FastAPI.pdf' (pàg. 1 i 28-40)")

    c_cfg1, c_cfg2, c_cfg3 = st.columns(3)
    monument_sim = c_cfg1.selectbox(
        "Obra enfocada per la càmera de Unity:",
        ["Sagrada Família (1920x1080 JPEG)", "Parc Güell (1280x720 PNG)", "fitxer_corrupte.txt (Tipus MIME invàlid)"],
    )
    estat_token = c_cfg2.selectbox(
        "Capçalera Authorization: Bearer <token>",
        ["Token JWT Vàlid (usuari: alumne)", "Token JWT Caducat (> 30 min)", "Sense Token (Anònim)"],
    )
    pas_actiu = c_cfg3.slider("Inspeccionar etapa del cicle (1 a 7):", 1, 7, 1)

    es_imatge = not monument_sim.endswith(".txt")
    nom_obra = "Sagrada Família" if "Sagrada" in monument_sim else "Parc Güell"
    res_px = "1920x1080 px" if "1920" in monument_sim else "1280x720 px"
    mida_kb = 420.5 if "1920" in monument_sim else 285.0
    hash_img = hashlib.sha256(monument_sim.encode()).hexdigest()[:24]

    PASSOS_INFO = [
        (
            1,
            "Pas 1 · Unity (C#): Captura de píxels a l'escena 3D",
            "Unity (Frontend 3D)",
            "L'usuari col·loca la càmera virtual davant del monument i prem el botó de captura. Unity llegeix els píxels de la pantalla i els codifica en memòria.",
            f"// Codi C# a Unity\nbyte[] bytesFoto = ScreenCapture.CaptureScreenshotAsTexture().EncodeToJPG();\nDebug.Log(\"Foto capturada: {mida_kb} KB\");",
        ),
        (
            2,
            "Pas 2 · Unity (C#): Empaquetat HTTP POST (multipart/form-data)",
            "Xarxa HTTP + Corutina Unity",
            "Per no penalitzar la CPU ni afegir un +33% de mida amb Base64, Unity empaqueta el flux binari dins d'un formulari multipart/form-data i adjunta el token JWT a la capçalera Authorization.",
            f"POST http://127.0.0.1:5000/process HTTP/1.1\nAuthorization: Bearer {'eyJhbGciOiJIUzI1Ni...' if 'Vàlid' in estat_token else ('token_expirat' if 'Caducat' in estat_token else 'None')}\nContent-Type: multipart/form-data; boundary=---UnityBoundary\n\n[Flux binari: {monument_sim}]",
        ),
        (
            3,
            "Pas 3 · FastAPI Middleware i Depends(get_current_user)",
            "Barrera de Seguretat FastAPI",
            "Abans d'entrar a la funció de la ruta, CORSMiddleware verifica l'origen i la dependència get_current_user comprova la signatura HMAC-SHA256 i la caducitat del token JWT.",
            "HTTP 200 (Usuari verificat: 'alumne' -> Continua cap a l'endpoint)"
            if "Vàlid" in estat_token
            else "HTTP 401 Unauthorized -> Detail: 'Credencials invàlides o sessió caducada' (Es talla l'execució aquí!)",
        ),
        (
            4,
            "Pas 4 · FastAPI UploadFile i Validació MIME en RAM",
            "Gestió de Memòria FastAPI",
            "FastAPI rep el fitxer amb UploadFile (manté fins a 1 MB en RAM i bolca l'excés a disc temporal). Comprova que image.content_type comenci per 'image/' i llegeix els bytes amb await image.read().",
            f"image.content_type = '{'image/jpeg' if es_imatge else 'text/plain'}'\n"
            + (
                f"contents = await image.read() # {mida_kb} KB carregats a la RAM\nimatge_memoria = Image.open(io.BytesIO(contents)) # Resolució: {res_px}"
                if es_imatge
                else "raise HTTPException(status_code=400, detail='El document no és una imatge vàlida')"
            ),
        ),
        (
            5,
            "Pas 5 · Mòdul d'Intel·ligència Artificial + Cache SHA-256",
            "Motor d'Inferència IA",
            "Es calcula el resum SHA-256 dels bytes de la foto. Si la mateixa foto ja s'havia processat, @lru_cache retorna la predicció en <1 ms sense tornar a executar la xarxa neuronal.",
            f"hash_imatge = '{hash_img}...'\ntitol_predit = predir_monument_amb_cache(hash_imatge)\n# Resultat predit pel model d'IA: '{nom_obra}'",
        ),
        (
            6,
            "Pas 6 · Enllaç amb la Base de Dades Excel (Pandas)",
            "Persistència obres.xlsx",
            "FastAPI carrega obres.xlsx amb pd.read_excel(), filtra la fila on el títol coincideix amb la predicció de la IA i l'extreu com a diccionari net amb .iloc[0].to_dict().",
            f"df = pd.read_excel('obres.xlsx')\ncoincidencia = df[df['titol'].str.lower() == '{nom_obra.lower()}']\ndades_obra = coincidencia.iloc[0].to_dict()\n# -> {{\"id\": {1 if 'Sagrada' in nom_obra else 2}, \"titol\": \"{nom_obra}\", \"autor\": \"Antoni Gaudí\", \"any\": {1882 if 'Sagrada' in nom_obra else 1900}}}",
        ),
        (
            7,
            "Pas 7 · Resposta JSON 200 OK i Cartel·la 3D a Unity",
            "Serialització JSON -> Escena 3D",
            "FastAPI retorna el diccionari consolidat en JSON. La corutina de Unity es reprèn després del yield return, converteix el JSON amb JsonUtility.FromJson<T>() i desplega la cartel·la 3D flotant.",
            json.dumps(
                {
                    "estat": "Imatge processada amb èxit",
                    "usuari_autenticat": "alumne",
                    "detalls_tecnics": res_px,
                    "obra": {
                        "id": 1 if "Sagrada" in nom_obra else 2,
                        "titol": nom_obra,
                        "autor": "Antoni Gaudí",
                        "any": 1882 if "Sagrada" in nom_obra else 1900,
                    },
                },
                indent=2,
                ensure_ascii=False,
            ),
        ),
    ]

    # Comprovar si la petició s'atura al pas 3 o 4
    aturat_pas = None
    if "Vàlid" not in estat_token:
        aturat_pas = 3
    elif not es_imatge:
        aturat_pas = 4

    _, tit_p, capa_p, exp_p, codi_p = PASSOS_INFO[pas_actiu - 1]
    with st.container(border=True):
        st.markdown(f'<span class="upc-tag-blue">ETAPA {pas_actiu} DE 7 · {capa_p.upper()}</span>', unsafe_allow_html=True)
        st.markdown(f"#### {tit_p}")
        st.write(exp_p)
        if aturat_pas and pas_actiu > aturat_pas:
            avis_personalitzat(
                "error",
                f"Petició interrompuda a l'Etapa {aturat_pas}",
                f"Amb la configuració actual ({estat_token} / {monument_sim}), el servidor FastAPI ha tallat la petició a l'etapa {aturat_pas} i aquest pas no s'arriba a executar.",
            )
        else:
            st.code(codi_p, language="python" if pas_actiu in (3, 4, 5, 6) else "json")


# ---------------------------------------------------------------------------
# TAB 2: CONSOLA SWAGGER UI INTERACTIVA (CRUD COMPLET + CERCA MULTI-PARÀMETRE)
# ---------------------------------------------------------------------------
with tab2:
    st.subheader("Consola Interactiva Swagger UI (`/docs`) — Simulació Completa del Backend")
    st.caption("Prova els 4 endpoints oficials dels apunts i del Problema 10 sobre la base de dades simulada obres.xlsx")

    if "db_obres_swagger" not in st.session_state:
        st.session_state["db_obres_swagger"] = [
            {"id": 1, "titol": "Sagrada Família", "autor": "Antoni Gaudí", "any": 1882},
            {"id": 2, "titol": "Parc Güell", "autor": "Antoni Gaudí", "any": 1900},
            {"id": 3, "titol": "Casa Batlló", "autor": "Antoni Gaudí", "any": 1904},
            {"id": 4, "titol": "Casa Milà (La Pedrera)", "autor": "Antoni Gaudí", "any": 1906},
            {"id": 5, "titol": "Palau de la Música Catalana", "autor": "Lluís Domènech i Montaner", "any": 1905},
        ]

    col_sw1, col_sw2 = st.columns([1.35, 1.65])
    with col_sw1:
        with st.container(border=True):
            endpoint_sel = st.selectbox(
                "Selecciona l'Endpoint de FastAPI a executar:",
                [
                    "GET /obres/autor/{nom_autor} (Path + Query Parameters)",
                    "POST /obres (Crear obra + Validació Pydantic + ID invariant)",
                    "PUT /obres/{id_obra} (Actualització parcial ObraActualitzacioEntrada)",
                    "DELETE /obres/{id_obra} (Eliminar registre per ID)",
                ],
            )

            if endpoint_sel.startswith("GET"):
                nom_autor_q = st.text_input("Path Parameter {nom_autor} (obligatori):", value="Antoni Gaudí")
                c_q1, c_q2 = st.columns(2)
                any_min_q = c_q1.number_input("Query: any_minim", value=1880, step=10)
                any_max_q = c_q2.number_input("Query: any_maxim", value=1910, step=10)
                c_q3, c_q4 = st.columns(2)
                detallat_q = c_q3.checkbox("Query: detallat=True", value=True)
                limit_q = c_q4.text_input("Query: limit (int, prova 'cinc' per veure error 422)", value="5")

                if st.button("Execute GET Request", type="primary", use_container_width=True):
                    hist["simulacions_executades"] += 1
                    try:
                        lim_int = int(limit_q)
                        if lim_int < 1:
                            raise ValueError()
                        trobades = [
                            o for o in st.session_state["db_obres_swagger"]
                            if nom_autor_q.strip().lower() in o["autor"].strip().lower()
                            and any_min_q <= o["any"] <= any_max_q
                        ][:lim_int]
                        if not detallat_q:
                            trobades = [{"id": o["id"], "titol": o["titol"]} for o in trobades]
                        st.session_state["ultim_swagger"] = (
                            200,
                            f"GET /obres/autor/{nom_autor_q}?any_minim={any_min_q}&any_maxim={any_max_q}&detallat={str(detallat_q).lower()}&limit={lim_int}",
                            {"total_trobades": len(trobades), "filtres": {"any_minim": any_min_q, "any_maxim": any_max_q, "detallat": detallat_q}, "obres": trobades},
                        )
                    except ValueError:
                        st.session_state["ultim_swagger"] = (
                            422,
                            f"GET /obres/autor/{nom_autor_q}?limit={limit_q}",
                            {"detail": [{"loc": ["query", "limit"], "msg": "Input should be a valid integer (>= 1)", "type": "int_parsing"}]},
                        )

            elif endpoint_sel.startswith("POST"):
                tit_p = st.text_input("Body JSON: titol (3..100 caràcters)", value="Hospital de Sant Pau")
                aut_p = st.text_input("Body JSON: autor (mín. 2 caràcters)", value="Lluís Domènech i Montaner")
                any_p = st.number_input("Body JSON: any (0..2026)", value=1902, step=1)
                if st.button("Execute POST /obres", type="primary", use_container_width=True):
                    hist["simulacions_executades"] += 1
                    errs = []
                    if not (3 <= len(tit_p.strip()) <= 100):
                        errs.append({"loc": ["body", "titol"], "msg": "String should have between 3 and 100 characters"})
                    if len(aut_p.strip()) < 2:
                        errs.append({"loc": ["body", "autor"], "msg": "String should have at least 2 characters"})
                    if not (0 <= any_p <= 2026):
                        errs.append({"loc": ["body", "any"], "msg": "Input should be between 0 and 2026"})
                    if errs:
                        st.session_state["ultim_swagger"] = (422, "POST /obres", {"detail": errs})
                    else:
                        db = st.session_state["db_obres_swagger"]
                        nou_id = (max(o["id"] for o in db) + 1) if db else 1
                        nou = {"id": nou_id, "titol": tit_p.strip(), "autor": aut_p.strip(), "any": int(any_p)}
                        db.append(nou)
                        st.session_state["ultim_swagger"] = (201, "POST /obres", {"missatge": "Inserit amb èxit", "dades": nou})

            elif endpoint_sel.startswith("PUT"):
                id_put = st.number_input("Path Parameter {id_obra}:", value=1, step=1)
                nou_any_put = st.number_input("Body JSON: nou valor per a 'any' (0..2026):", value=1883, step=1)
                if st.button("Execute PUT /obres/{id_obra}", type="primary", use_container_width=True):
                    hist["simulacions_executades"] += 1
                    if not (0 <= nou_any_put <= 2026):
                        st.session_state["ultim_swagger"] = (422, f"PUT /obres/{id_put}", {"detail": [{"loc": ["body", "any"], "msg": "ge=0, le=2026"}]})
                    else:
                        trobat = None
                        for o in st.session_state["db_obres_swagger"]:
                            if o["id"] == id_put:
                                o["any"] = int(nou_any_put)
                                trobat = o
                                break
                        if not trobat:
                            st.session_state["ultim_swagger"] = (404, f"PUT /obres/{id_put}", {"detail": "HTTP 404 Not Found: Obra inexistent"})
                        else:
                            st.session_state["ultim_swagger"] = (200, f"PUT /obres/{id_put}", {"missatge": "Actualitzat correctament", "obra": trobat})

            else:
                id_del = st.number_input("Path Parameter {id_obra} a eliminar:", value=2, step=1)
                if st.button("Execute DELETE /obres/{id_obra}", type="primary", use_container_width=True):
                    hist["simulacions_executades"] += 1
                    db = st.session_state["db_obres_swagger"]
                    idx_borrar = next((i for i, o in enumerate(db) if o["id"] == id_del), None)
                    if idx_borrar is None:
                        st.session_state["ultim_swagger"] = (404, f"DELETE /obres/{id_del}", {"detail": "Aquesta obra no existeix"})
                    else:
                        eliminada = db.pop(idx_borrar)
                        st.session_state["ultim_swagger"] = (
                            200,
                            f"DELETE /obres/{id_del}",
                            {"missatge": f"L'obra '{eliminada['titol']}' s'ha eliminat. Observa que els IDs de la resta d'obres es mantenen invariants!"},
                        )

    with col_sw2:
        if "ultim_swagger" in st.session_state:
            codi_http, url_crida, cos_resp = st.session_state["ultim_swagger"]
            tipus_av = "exit" if codi_http in (200, 201) else ("alerta" if codi_http == 404 else "error")
            avis_personalitzat(tipus_av, f"Resposta HTTP {codi_http} — {url_crida}", "Resposta JSON generada pel motor FastAPI:")
            st.code(json.dumps(cos_resp, indent=2, ensure_ascii=False), language="json")

        st.markdown("#### Taula `obres.xlsx` en Memòria (`df.to_dict(orient='records')`)")
        st.dataframe(pd.DataFrame(st.session_state["db_obres_swagger"]), hide_index=True, use_container_width=True)


# ---------------------------------------------------------------------------
# TAB 3: LABORATORI DE SEGURETAT OAUTH2 + JWT + BCRYPT (Cap. 6.3 i Prob. 5 i 8)
# ---------------------------------------------------------------------------
with tab3:
    st.subheader("Inspector Criptogràfic en Viu: Tokens JWT (`Header.Payload.Signature`) i Verificació de Frau")
    st.caption("Basat en: Desenvolupament Backend amb FastAPI.pdf (pàg. 34-40) i Exercicis FastAPI.pdf (Problemes 5 i 8)")

    col_j1, col_j2 = st.columns([1.2, 1.8])
    with col_j1:
        with st.container(border=True):
            st.markdown("#### 1. Emissió del Token (`POST /token`)")
            usuari_jwt = st.text_input("Identitat de l'usuari (camp 'sub' del Payload):", value="alumne")
            secret_srv = st.text_input("Clau secreta del servidor (SECRET_KEY):", value="clau_super_secreta_art_2026")
            min_vida = st.slider("Temps des de l'emissió (minuts, límit = 30 min):", 5, 60, 15, 5)
            intent_atac = st.checkbox("Simular atac: modificar 'sub' a 'professor' sense saber la SECRET_KEY")

    with col_j2:
        header_dict = {"alg": "HS256", "typ": "JWT"}
        ara = datetime.now(timezone.utc)
        exp_dt = ara + timedelta(minutes=(30 - min_vida))
        payload_real = {"sub": usuari_jwt, "exp": int(exp_dt.timestamp()), "rol": "estudiant"}

        b64_h = base64.urlsafe_b64encode(json.dumps(header_dict).encode()).decode().rstrip("=")
        b64_p = base64.urlsafe_b64encode(json.dumps(payload_real).encode()).decode().rstrip("=")
        signatura_legitima = hmac.new(secret_srv.encode(), f"{b64_h}.{b64_p}".encode(), hashlib.sha256).hexdigest()[:32]

        if intent_atac:
            payload_enviat = {"sub": "professor", "exp": int(exp_dt.timestamp()), "rol": "admin"}
            b64_p_enviat = base64.urlsafe_b64encode(json.dumps(payload_enviat).encode()).decode().rstrip("=")
        else:
            payload_enviat = payload_real
            b64_p_enviat = b64_p

        signatura_recalculada = hmac.new(secret_srv.encode(), f"{b64_h}.{b64_p_enviat}".encode(), hashlib.sha256).hexdigest()[:32]

        st.markdown("**Token JWT empaquetat (`Header.Payload.Signature`):**")
        st.code(f"{b64_h}.{b64_p_enviat}.{signatura_legitima}", language="text")

        c_p1, c_p2 = st.columns(2)
        with c_p1:
            st.markdown("**1. Header (Base64Url, NO encriptat)**")
            st.code(json.dumps(header_dict, indent=2), language="json")
        with c_p2:
            st.markdown("**2. Payload viatjant per la xarxa**")
            st.code(json.dumps(payload_enviat, indent=2), language="json")

        if intent_atac:
            avis_personalitzat(
                "error",
                "Frau Criptogràfic Detectat per jwt.decode() -> HTTP 401 Unauthorized",
                f"Signatura del paquet: <code>{signatura_legitima}</code><br>"
                f"Signatura recalculada pel servidor amb SECRET_KEY: <code>{signatura_recalculada}</code><br>"
                "Com que no coincideixen matemàticament, FastAPI rebutja la petició a l'instant sense consultar cap base de dades.",
            )
        elif min_vida > 30:
            avis_personalitzat(
                "alerta",
                f"Token Caducat ({min_vida} min > 30 min) -> jwt.ExpiredSignatureError",
                "La signatura és autèntica, però el camp 'exp' ja ha superat el temps límit. FastAPI retorna HTTP 401 Unauthorized amb WWW-Authenticate: Bearer.",
            )
        else:
            avis_personalitzat(
                "exit",
                "Verificació Stateless Correcta (200 OK)",
                f"La signatura HMAC-SHA256 coincideix (<code>{signatura_legitima}</code>) i resten {30 - min_vida} minuts de validesa.",
            )


# ---------------------------------------------------------------------------
# TAB 4: SIMULADOR UNITY C# <-> FASTAPI (/robot/decisio)
# ---------------------------------------------------------------------------
with tab4:
    st.subheader("Simulació del Client HTTP a Unity i l'Endpoint POST /robot/decisio")
    st.caption("Basat en el document: Connexio entre Unity i FastAPI.pdf (pàgines 5 a 10)")

    col_u1, col_u2 = st.columns([1.2, 2])
    with col_u1:
        with st.container(border=True):
            bateria = st.slider("Nivell de bateria del robot (%)", min_value=-20, max_value=130, value=15, step=5)
            simular_fallo = st.selectbox(
                "Estat de la xarxa / servidor",
                [
                    "200 OK (Servidor FastAPI actiu)",
                    "Sense connexió (Servidor FastAPI aturat)",
                    "404 Not Found (Ruta inexistent)",
                    "500 Internal Server Error",
                ],
            )

    with col_u2:
        payload_unity = {"bateria": bateria}
        json_enviado = json.dumps(payload_unity, indent=2)

        if simular_fallo.startswith("Sense connexió"):
            uwr_result = "ConnectionError"
            http_code = 0
            resp_json = ""
            console_log = "No s'ha pogut consultar la decisió.\nCodi HTTP: 0\nError: Cannot connect to destination host"
        elif simular_fallo.startswith("404"):
            uwr_result = "ProtocolError"
            http_code = 404
            resp_json = json.dumps({"detail": "Not Found"}, indent=2)
            console_log = f"No s'ha pogut consultar la decisió.\nCodi HTTP: 404\nResposta: {resp_json}"
        elif simular_fallo.startswith("500"):
            uwr_result = "ProtocolError"
            http_code = 500
            resp_json = json.dumps({"detail": "Internal Server Error"}, indent=2)
            console_log = f"No s'ha pogut consultar la decisió.\nCodi HTTP: 500\nResposta: {resp_json}"
        elif bateria < 0 or bateria > 100:
            uwr_result = "ProtocolError"
            http_code = 422
            resp_json = json.dumps({"detail": [{"loc": ["body", "bateria"], "msg": "Field(ge=0, le=100)"}]}, indent=2)
            console_log = f"Error de validació Pydantic (HTTP 422):\n{resp_json}"
        else:
            uwr_result = "Success"
            http_code = 200
            datos_resp = (
                {"accio": "tornar_base", "missatge": "Bateria baixa. Torna a la base."}
                if bateria < 20
                else {"accio": "continuar", "missatge": "Bateria suficient. Continua l'exploració."}
            )
            resp_json = json.dumps(datos_resp, indent=2, ensure_ascii=False)
            console_log = f"Codi HTTP: 200\nAcció recomanada: {datos_resp['accio']}\nMissatge: {datos_resp['missatge']}"

        m1, m2, m3 = st.columns(3)
        m1.metric("peticio.result", uwr_result)
        m2.metric("peticio.responseCode", http_code)
        m3.metric("Fil principal de Unity", "60 FPS (No bloquejat)")

        c_req, c_res = st.columns(2)
        with c_req:
            st.markdown("**JSON enviat (`UploadHandlerRaw`)**")
            st.code(json_enviado, language="json")
        with c_res:
            st.markdown("**JSON rebut (`DownloadHandlerBuffer`)**")
            st.code(resp_json if resp_json else "// Sense resposta", language="json")
        st.code(console_log, language="text")


# ---------------------------------------------------------------------------
# TAB 5: BENCHMARK ASINCRONIA I CACHE SHA-256
# ---------------------------------------------------------------------------
with tab5:
    st.subheader("Comparativa de Rendiment: `time.sleep` vs `asyncio.gather` + `@lru_cache`")
    c_sim1, c_sim2 = st.columns([1.2, 2])
    with c_sim1:
        with st.container(border=True):
            num_sensores = st.slider("Nombre de consultes externes I/O concurrents", 2, 6, 2)
            latencia_io = st.slider("Latència de xarxa per consulta (segons)", 0.5, 3.0, 2.0, 0.5)

    with c_sim2:
        t_sincrono = num_sensores * latencia_io
        t_asincrono = latencia_io
        b1, b2, b3 = st.columns(3)
        b1.metric("Síncron (time.sleep)", f"{t_sincrono:.1f} s", "Bloqueja l'Event Loop")
        b2.metric("Asíncron (asyncio.gather)", f"{t_asincrono:.1f} s", f"Estalvi: {t_sincrono - t_asincrono:.1f} s")
        b3.metric("Inferència amb Cache Hit", "0.0004 s", "Clau SHA-256 en RAM")

        df_comp = pd.DataFrame(
            {
                "Arquitectura": [
                    "1. Síncron bloquejant (time.sleep)",
                    "2. Asíncron concurrent (asyncio.gather)",
                    "3. Inferència IA 1a vegada (Cache Miss)",
                    "4. Inferència IA 2a vegada (Cache Hit SHA-256)",
                ],
                "Temps de resposta (s)": [t_sincrono, t_asincrono, 2.0, 0.001],
            }
        )
        st.bar_chart(df_comp.set_index("Arquitectura"), horizontal=True)
