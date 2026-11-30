import hashlib
import json

import pandas as pd
import streamlit as st

from utils import cabecera_universitaria

cabecera_universitaria(
    kicker="LABORATORI VIRTUAL D'ARQUITECTURA · UNITY + FASTAPI + STREAMLIT",
    titulo="Simulador Interactiu de l'Arquitectura del Projecte",
    subtitulo=(
        "Experimenta en directe amb els casos pràctics centrals dels apunts sense necessitat d'aixecar "
        "un servidor extern: la comunicació HTTP entre Unity i FastAPI (/robot/decisio), l'impacte de l'asincronia "
        "i la memòria cau LRU amb SHA-256 en la inferència d'IA, i la validació automàtica d'esquemes amb Pydantic."
    ),
)

tab1, tab2, tab3 = st.tabs([
    "1. Simulador Unity C# <-> FastAPI (/robot/decisio)",
    "2. Benchmark: Síncron vs Asíncron + Cache SHA-256",
    "3. Validador Pydantic i Catàleg Excel (obres.xlsx)",
])

with tab1:
    st.subheader("Simulació del client HTTP a Unity i l'endpoint POST /robot/decisio")
    st.caption("Basat en el document: Connexio entre Unity i FastAPI.pdf (pàgines 5 a 10)")

    col_u1, col_u2 = st.columns([1.2, 2])
    with col_u1:
        with st.container(border=True):
            st.markdown("#### Paràmetres enviats des de Unity")
            bateria = st.slider("Nivell de bateria del robot (%)", min_value=-20, max_value=130, value=15, step=5)
            st.radio(
                "Mecanisme d'espera a Unity (C#)",
                ["Corutina (IEnumerator + yield return)", "Unity 6 Async (async Awaitable + await)"],
            )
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
            uwr_result = "UnityWebRequest.Result.ConnectionError"
            http_code = 0
            resp_json = ""
            console_log = (
                "No s'ha pogut consultar la decisió.\n"
                "Codi HTTP: 0\n"
                "Error: Cannot connect to destination host (127.0.0.1:8000)"
            )
        elif simular_fallo.startswith("404"):
            uwr_result = "UnityWebRequest.Result.ProtocolError"
            http_code = 404
            resp_json = json.dumps({"detail": "Not Found"}, indent=2)
            console_log = f"No s'ha pogut consultar la decisió.\nCodi HTTP: 404\nResposta: {resp_json}"
        elif simular_fallo.startswith("500"):
            uwr_result = "UnityWebRequest.Result.ProtocolError"
            http_code = 500
            resp_json = json.dumps({"detail": "Internal Server Error"}, indent=2)
            console_log = f"No s'ha pogut consultar la decisió.\nCodi HTTP: 500\nResposta: {resp_json}"
        elif bateria < 0 or bateria > 100:
            uwr_result = "UnityWebRequest.Result.ProtocolError"
            http_code = 422
            resp_json = json.dumps(
                {
                    "detail": [
                        {
                            "loc": ["body", "bateria"],
                            "msg": "Input should be between 0 and 100 (Field ge=0, le=100)",
                            "type": "value_error",
                        }
                    ]
                },
                indent=2,
            )
            console_log = f"Error de validació Pydantic (HTTP 422 Unprocessable Entity):\n{resp_json}"
        else:
            uwr_result = "UnityWebRequest.Result.Success"
            http_code = 200
            if bateria < 20:
                datos_resp = {"accio": "tornar_base", "missatge": "Bateria baixa. Torna a la base."}
            else:
                datos_resp = {"accio": "continuar", "missatge": "Bateria suficient. Continua l'exploració."}
            resp_json = json.dumps(datos_resp, indent=2, ensure_ascii=False)
            console_log = (
                f"Codi HTTP: 200\n"
                f"Acció recomanada: {datos_resp['accio']}\n"
                f"Missatge: {datos_resp['missatge']}"
            )

        m1, m2, m3 = st.columns(3)
        m1.metric("Propietat peticio.result", uwr_result.split(".")[-1])
        m2.metric("Propietat peticio.responseCode", http_code)
        m3.metric("Fil principal de Unity", "No bloquejat (60 FPS)")

        c_req, c_res = st.columns(2)
        with c_req:
            st.markdown("**Cos JSON enviat per Unity (`UploadHandlerRaw`)**")
            st.code(json_enviado, language="json")
        with c_res:
            st.markdown("**Resposta de FastAPI (`DownloadHandlerBuffer`)**")
            st.code(resp_json if resp_json else "// Sense resposta del servidor", language="json")

        st.markdown("**Sortida a la Console de Unity (`Debug.Log` / `Debug.LogError`)**")
        st.code(console_log, language="text")


with tab2:
    st.subheader("Impacte d'Asincronia (`asyncio.gather`) i Memòria Cau (`@lru_cache` + SHA-256)")
    st.caption("Basat en: Desenvolupament Backend amb FastAPI.pdf (cap. 3 i 7) i Exercicis FastAPI.pdf (Problemes 1 i 9)")

    c_sim1, c_sim2 = st.columns([1.2, 2])
    with c_sim1:
        with st.container(border=True):
            num_sensores = st.slider("Nombre de consultes externes I/O concurrents", 2, 6, 2)
            latencia_io = st.slider("Latència de xarxa per consulta (segons)", 0.5, 3.0, 2.0, 0.5)
            obra_capturada = st.selectbox(
                "Fotografia enviada per Unity a POST /inferencia-intel·ligent",
                ["Sagrada Família (captura_01.jpg)", "Parc Güell (captura_02.jpg)", "Casa Batlló (captura_03.jpg)"],
            )

    with c_sim2:
        t_sincrono = num_sensores * latencia_io
        t_asincrono = latencia_io
        hash_sha256 = hashlib.sha256(obra_capturada.encode("utf-8")).hexdigest()

        b1, b2, b3 = st.columns(3)
        b1.metric("Amb time.sleep() (Bloquejant)", f"{t_sincrono:.1f} s", "Congela l'Event Loop")
        b2.metric("Amb asyncio.gather() (Asíncron)", f"{t_asincrono:.1f} s", f"Estalvi: {t_sincrono - t_asincrono:.1f} s")
        b3.metric("Inferència IA amb Cache Hit", "0.0004 s", "Sense reexecutar el model")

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
        st.bar_chart(df_comp.set_index("Arquitectura"), horizontal=True, color="#005A9C")
        st.markdown(f"**Clau hashable calculada per a `@lru_cache(maxsize=64)` (`SHA-256`):** `{hash_sha256}`")


with tab3:
    st.subheader("Simulador de Validació Pydantic (`ObraEntrada`) i Persistència a `obres.xlsx`")
    st.caption("Basat en: Desenvolupament Backend amb FastAPI.pdf (cap. 2 i 4) i Exercicis FastAPI.pdf (Problemes 3 i 10)")

    if "catalogo_simulado" not in st.session_state:
        st.session_state["catalogo_simulado"] = [
            {"id": 1, "titol": "Sagrada Família", "autor": "Antoni Gaudí", "any": 1882},
            {"id": 2, "titol": "Parc Güell", "autor": "Antoni Gaudí", "any": 1900},
            {"id": 3, "titol": "Casa Batlló", "autor": "Antoni Gaudí", "any": 1904},
        ]

    col_p1, col_p2 = st.columns([1.2, 1.8])
    with col_p1:
        with st.form("form_pydantic_obra"):
            st.markdown("#### Enviar petició `POST /obres`")
            titol_in = st.text_input("Camp titol (min_length=3, max_length=100)", value="Casa Milà (La Pedrera)")
            autor_in = st.text_input("Camp autor (min_length=2)", value="Antoni Gaudí")
            any_in = st.number_input("Camp any (ge=0, le=2026)", value=1906, step=1)
            enviar_obra = st.form_submit_button("Validar amb Pydantic i Inserir", use_container_width=True, type="primary")

        if enviar_obra:
            errores = []
            if len(titol_in.strip()) < 3 or len(titol_in.strip()) > 100:
                errores.append({"loc": ["body", "titol"], "msg": "String should have between 3 and 100 characters"})
            if len(autor_in.strip()) < 2:
                errores.append({"loc": ["body", "autor"], "msg": "String should have at least 2 characters"})
            if any_in < 0 or any_in > 2026:
                errores.append({"loc": ["body", "any"], "msg": "Input should be between 0 and 2026 (ge=0, le=2026)"})

            if errores:
                st.error("HTTP 422 Unprocessable Entity — Rebutjat automàticament per Pydantic")
                st.code(json.dumps({"detail": errores}, indent=2, ensure_ascii=False), language="json")
            else:
                obres = st.session_state["catalogo_simulado"]
                nou_id = (max(o["id"] for o in obres) + 1) if obres else 1
                nou_reg = {"id": nou_id, "titol": titol_in.strip(), "autor": autor_in.strip(), "any": int(any_in)}
                obres.append(nou_reg)
                st.success("HTTP 201 Created — Registre validat i inserit amb ID auto-incremental")
                st.code(json.dumps({"missatge": "Inserit amb èxit", "dades": nou_reg}, indent=2, ensure_ascii=False), language="json")

    with col_p2:
        st.markdown("#### Estat a la memòria (`df.to_dict(orient='records')`)")
        df_cat = pd.DataFrame(st.session_state["catalogo_simulado"])
        st.dataframe(df_cat, hide_index=True, use_container_width=True)
        if st.button("Restaurar catàleg inicial"):
            del st.session_state["catalogo_simulado"]
            st.rerun()
