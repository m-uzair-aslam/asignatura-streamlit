import hashlib
import json

import pandas as pd
import streamlit as st

from utils import cabecera_universitaria

cabecera_universitaria(
    kicker="LABORATORI VIRTUAL D'ARQUITECTURA · UNITY + FASTAPI + STREAMLIT",
    titulo="Simulador Interactivo de la Arquitectura del Proyecto",
    subtitulo=(
        "Experimenta en directo con los tres casos prácticos centrales de los apuntes sin necesidad de levantar "
        "un servidor externo: la comunicación HTTP entre Unity y FastAPI (/robot/decisio), el impacto de la asincronía "
        "y la caché LRU con SHA-256 en la inferencia de IA, y la validación automática de esquemas con Pydantic."
    ),
)

tab1, tab2, tab3 = st.tabs([
    "1. Simulador Unity C# <-> FastAPI (/robot/decisio)",
    "2. Benchmark: Síncrono vs Asíncrono + Caché SHA-256",
    "3. Validador Pydantic & Catálogo Excel (obres.xlsx)",
])

with tab1:
    st.subheader("Simulación del cliente HTTP en Unity y el endpoint POST /robot/decisio")
    st.caption("Basado en el documento: Connexio entre Unity i FastAPI.pdf (páginas 5 a 10)")

    col_u1, col_u2 = st.columns([1.2, 2])
    with col_u1:
        with st.container(border=True):
            st.markdown("#### Parámetros enviados desde Unity")
            bateria = st.slider("Nivel de batería del robot (%)", min_value=-20, max_value=130, value=15, step=5)
            metodo_asincrono = st.radio(
                "Mecanismo de espera en Unity (C#)",
                ["Corutina (IEnumerator + yield return)", "Unity 6 Async (async Awaitable + await)"],
            )
            simular_fallo = st.selectbox(
                "Estado de la red / servidor",
                [
                    "200 OK (Servidor FastAPI activo)",
                    "Sin conexión (Servidor FastAPI apagado)",
                    "404 Not Found (Ruta equivocada)",
                    "500 Internal Server Error",
                ],
            )

    with col_u2:
        # Construcción de la petición y respuesta real según las reglas del PDF
        payload_unity = {"bateria": bateria}
        json_enviado = json.dumps(payload_unity, indent=2)

        if simular_fallo.startswith("Sin conexión"):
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
            # Validación Pydantic Field(ge=0, le=100)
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
        m1.metric("Propiedad peticio.result", uwr_result.split(".")[-1])
        m2.metric("Propiedad peticio.responseCode", http_code)
        m3.metric("Hilo principal de Unity", "No bloqueado (60 FPS)")

        c_req, c_res = st.columns(2)
        with c_req:
            st.markdown("**Cuerpo JSON enviado por Unity (`UploadHandlerRaw`)**")
            st.code(json_enviado, language="json")
        with c_res:
            st.markdown("**Respuesta de FastAPI (`DownloadHandlerBuffer`)**")
            st.code(resp_json if resp_json else "// Sin respuesta del servidor", language="json")

        st.markdown("**Salida en la Console de Unity (`Debug.Log` / `Debug.LogError`)**")
        st.code(console_log, language="text")


with tab2:
    st.subheader("Impacto de Asincronía (`asyncio.gather`) y Caché (`@lru_cache` + SHA-256)")
    st.caption("Basado en: Desenvolupament Backend amb FastAPI.pdf (cap. 3 y 7) y Exercicis FastAPI.pdf (Problemas 1 y 9)")

    c_sim1, c_sim2 = st.columns([1.2, 2])
    with c_sim1:
        with st.container(border=True):
            num_sensores = st.slider("Número de consultas externas I/O concurrentes", 2, 6, 2)
            latencia_io = st.slider("Latencia de red por consulta (segundos)", 0.5, 3.0, 2.0, 0.5)
            obra_capturada = st.selectbox(
                "Fotografía enviada por Unity a POST /inferencia-intel·ligent",
                ["Sagrada Família (captura_01.jpg)", "Parc Güell (captura_02.jpg)", "Casa Batlló (captura_03.jpg)"],
            )

    with c_sim2:
        t_sincrono = num_sensores * latencia_io
        t_asincrono = latencia_io
        hash_sha256 = hashlib.sha256(obra_capturada.encode("utf-8")).hexdigest()

        b1, b2, b3 = st.columns(3)
        b1.metric("Con time.sleep() (Bloqueante)", f"{t_sincrono:.1f} s", "Bloquea Event Loop")
        b2.metric("Con asyncio.gather() (Asíncrono)", f"{t_asincrono:.1f} s", f"Ahorro: {t_sincrono - t_asincrono:.1f} s")
        b3.metric("Inferencia IA con Cache Hit", "0.0004 s", "Sin reejecutar red neuronal")

        df_comp = pd.DataFrame(
            {
                "Arquitectura": [
                    "1. Síncrono bloqueante (time.sleep)",
                    "2. Asíncrono concurrente (asyncio.gather)",
                    "3. Inferencia IA 1ª vez (Cache Miss)",
                    "4. Inferencia IA 2ª vez (Cache Hit SHA-256)",
                ],
                "Tiempo de respuesta (s)": [t_sincrono, t_asincrono, 2.0, 0.001],
            }
        )
        st.bar_chart(df_comp.set_index("Arquitectura"), horizontal=True, color="#005A9C")
        st.markdown(f"**Clave hashable calculada para `@lru_cache(maxsize=64)` (`SHA-256`):** `{hash_sha256}`")


with tab3:
    st.subheader("Simulador de Validación Pydantic (`ObraEntrada`) y Persistencia en `obres.xlsx`")
    st.caption("Basado en: Desenvolupament Backend amb FastAPI.pdf (cap. 2 y 4) y Exercicis FastAPI.pdf (Problemas 3 y 10)")

    if "catalogo_simulado" not in st.session_state:
        st.session_state["catalogo_simulado"] = [
            {"id": 1, "titol": "Sagrada Família", "autor": "Antoni Gaudí", "any": 1882},
            {"id": 2, "titol": "Parc Güell", "autor": "Antoni Gaudí", "any": 1900},
            {"id": 3, "titol": "Casa Batlló", "autor": "Antoni Gaudí", "any": 1904},
        ]

    col_p1, col_p2 = st.columns([1.2, 1.8])
    with col_p1:
        with st.form("form_pydantic_obra"):
            st.markdown("#### Enviar petición `POST /obres`")
            titol_in = st.text_input("Campo titol (min_length=3, max_length=100)", value="Casa Milà (La Pedrera)")
            autor_in = st.text_input("Campo autor (min_length=2)", value="Antoni Gaudí")
            any_in = st.number_input("Campo any (ge=0, le=2026)", value=1906, step=1)
            enviar_obra = st.form_submit_button("Validar con Pydantic e Insertar", use_container_width=True, type="primary")

        if enviar_obra:
            errores = []
            if len(titol_in.strip()) < 3 or len(titol_in.strip()) > 100:
                errores.append({"loc": ["body", "titol"], "msg": "String should have between 3 and 100 characters"})
            if len(autor_in.strip()) < 2:
                errores.append({"loc": ["body", "autor"], "msg": "String should have at least 2 characters"})
            if any_in < 0 or any_in > 2026:
                errores.append({"loc": ["body", "any"], "msg": "Input should be between 0 and 2026 (ge=0, le=2026)"})

            if errores:
                st.error("HTTP 422 Unprocessable Entity — Rechazado automáticamente por Pydantic")
                st.code(json.dumps({"detail": errores}, indent=2, ensure_ascii=False), language="json")
            else:
                obres = st.session_state["catalogo_simulado"]
                nou_id = (max(o["id"] for o in obres) + 1) if obres else 1
                nou_reg = {"id": nou_id, "titol": titol_in.strip(), "autor": autor_in.strip(), "any": int(any_in)}
                obres.append(nou_reg)
                st.success("HTTP 201 Created — Registro validado e insertado con ID auto-incremental")
                st.code(json.dumps({"missatge": "Inserit amb èxit", "dades": nou_reg}, indent=2, ensure_ascii=False), language="json")

    with col_p2:
        st.markdown("#### Estado en memoria (`df.to_dict(orient='records')`)")
        df_cat = pd.DataFrame(st.session_state["catalogo_simulado"])
        st.dataframe(df_cat, hide_index=True, use_container_width=True)
        if st.button("Restaurar catálogo inicial"):
            del st.session_state["catalogo_simulado"]
            st.rerun()
