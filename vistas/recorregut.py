from datetime import datetime

import pandas as pd
import streamlit as st

from utils import (
    avis_personalitzat,
    cabecera_universitaria,
    escanear,
    html_limpio,
    obtener_historial_estudiant,
    obtener_progreso,
)

cabecera_universitaria(
    kicker="GUIA DE L'ESTUDIANT I EXPEDIENT D'APRENENTATGE",
    titulo="El Meu Recorregut a l'Assignatura",
    subtitulo=(
        "Fes un seguiment complet del teu avanç: quins documents teòrics i fulls d'exercicis ja has treballat, "
        "quins reptes de programació has superat, quina és la teva evolució als qüestionaris i quin és el següent pas recomanat."
    ),
)

df = escanear()
completados = obtener_progreso()
hist = obtener_historial_estudiant()

apunts_df = df[df.clave == "apuntes"]
exerc_df = df[df.clave == "ejercicios"]

apunts_fets = sum(1 for r in apunts_df.ruta if r in completados)
exerc_fets = sum(1 for r in exerc_df.ruta if r in completados)
reptes_fets = len(hist["reptes_codi_superats"])
tests_fets = hist["tests_completats"]

# Càlcul de la puntuació global del recorregut (sobre 100%)
pes_apunts = (apunts_fets / len(apunts_df) * 35) if len(apunts_df) > 0 else 0
pes_exerc = (exerc_fets / len(exerc_df) * 25) if len(exerc_df) > 0 else 0
pes_tests = min(hist["millor_nota_test"] / 10.0, 1.0) * 20
pes_reptes = (reptes_fets / 4.0) * 20
progres_global = round(pes_apunts + pes_exerc + pes_tests + pes_reptes)

if progres_global < 25:
    nivell = "Fase 1 · Iniciació als Fonaments"
elif progres_global < 60:
    nivell = "Fase 2 · Desenvolupament d'Arquitectura"
elif progres_global < 90:
    nivell = "Fase 3 · Integració Avançada Full-Stack"
else:
    nivell = "Fase 4 · Domini Complet de l'Assignatura"

m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Progrés Global", f"{progres_global}%", nivell.split("·")[-1].strip())
m2.metric("Apunts Llegits", f"{apunts_fets} / {len(apunts_df)}", f"{int(apunts_df[apunts_df.ruta.isin(completados)].paginas.sum())} pàg. llegides")
m3.metric("Exercicis Treballats", f"{exerc_fets} / {len(exerc_df)}", "Enunciats i solucions")
m4.metric("Tests i Millor Nota", f"{hist['millor_nota_test']:.1f} / 10", f"{tests_fets} intents realitzats")
m5.metric("Reptes de Codi", f"{reptes_fets} / 4", " Auto-avaluador superat")

st.progress(progres_global / 100.0, text=f"Estat global del teu recorregut acadèmic: {progres_global}% ({nivell})")

st.divider()

# Itinerari recomanat pas a pas en 4 etapes
st.subheader("1. Itinerari d'Estudi Recomanat Pas a Pas")
st.caption("Marca els documents directament des d'aquí a mesura que els vagis completant:")

etapa1, etapa2, etapa3, etapa4 = st.columns(4)

ETAPES = [
    (
        etapa1,
        "Etapa 1 · Frontend Streamlit",
        "Entendre el cicle d'execució, `session_state`, `callbacks`, formularis i memòria cau.",
        ["apuntes/Streamlit (Python).pdf", "ejercicios/Exercicis Streamlit.pdf", "ejercicios/Solucions Exercicis Streamlit.pdf"],
    ),
    (
        etapa2,
        "Etapa 2 · Backend FastAPI",
        "Construir endpoints REST, validació `Pydantic`, asincronia, `UploadFile`, `JWT` i `CORS`.",
        ["apuntes/Desenvolupament Backend amb FastAPI.pdf", "ejercicios/Exercicis FastAPI.pdf", "ejercicios/Solucions Exercicis FastAPI.pdf"],
    ),
    (
        etapa3,
        "Etapa 3 · Integració Web + API",
        "Connectar Streamlit com a client HTTP de FastAPI amb `requests`, enviament de fitxers i Ollama.",
        ["apuntes/Integracio de Streamlit amb FastAPI.pdf"],
    ),
    (
        etapa4,
        "Etapa 4 · Client 3D Unity + API",
        "Comunicar escenes 3D en C# amb FastAPI usant `UnityWebRequest`, corutines i `Awaitable`.",
        ["apuntes/Connexio entre Unity i FastAPI.pdf"],
    ),
]

for col_ui, titol_etapa, desc_etapa, rutes_etapa in ETAPES:
    with col_ui:
        with st.container(border=True):
            fets_etapa = sum(1 for r in rutes_etapa if r in completados)
            tag_cls = "upc-tag-green" if fets_etapa == len(rutes_etapa) else "upc-tag-blue"
            tag_txt = "ETAPA COMPLETADA" if fets_etapa == len(rutes_etapa) else f"{fets_etapa}/{len(rutes_etapa)} COMPLETATS"
            st.markdown(f'<span class="{tag_cls}">{tag_txt}</span>', unsafe_allow_html=True)
            st.markdown(f"#### {titol_etapa}")
            st.caption(desc_etapa)
            for ruta_doc in rutes_etapa:
                nom_curt = ruta_doc.split("/")[-1].replace(".pdf", "")
                marcat = st.checkbox(
                    nom_curt,
                    value=(ruta_doc in completados),
                    key=f"rec_chk_{ruta_doc}",
                )
                if marcat and ruta_doc not in completados:
                    completados.add(ruta_doc)
                    st.toast(f"Completat: {nom_curt}")
                    st.rerun()
                elif not marcat and ruta_doc in completados:
                    completados.remove(ruta_doc)
                    st.rerun()

st.divider()

col_esq, col_dre = st.columns([1.4, 1.6])

with col_esq:
    st.subheader("2. Estat de les Activitats Pràctiques")
    with st.container(border=True):
        st.markdown("#### Reptes de Programació Superats")
        noms_reptes = [
            ("repte_1", "Repte 1 (Streamlit): Comptador amb session_state i Callback"),
            ("repte_2", "Repte 2 (FastAPI): Model Pydantic ObraEntrada amb Field"),
            ("repte_3", "Repte 3 (FastAPI): Endpoint Asíncron Concurrent amb asyncio.gather"),
            ("repte_4", "Repte 4 (FastAPI + IA): Memòria Cau @lru_cache amb Hash SHA-256"),
        ]
        for clau_r, tit_r in noms_reptes:
            superat = clau_r in hist["reptes_codi_superats"]
            estat_badge = '<span class="upc-tag-green">SUPERAT</span>' if superat else '<span class="upc-tag-amber">PENDENT</span>'
            st.markdown(f"{estat_badge} {tit_r}", unsafe_allow_html=True)

        st.divider()
        st.page_link("vistas/quiz.py", label="Anar a resoldre Tests i Reptes de Codi", icon=":material/fact_check:")
        st.page_link("vistas/laboratorio.py", label="Anar al Simulador Backend Complet", icon=":material/science:")

with col_dre:
    st.subheader("3. Quadern de Notes Personals i Exportació")
    with st.container(border=True):
        notes = st.text_area(
            "Anota aquí els teus dubtes, fórmules o punts clau per recordar abans de l'examen o pràctica:",
            value=hist.get("notes_personals", ""),
            height=175,
            placeholder="Ex. Recordar que a @st.cache_data els paràmetres amb guió baix (_id) no entren a la clau de cache...",
        )
        if notes != hist.get("notes_personals", ""):
            hist["notes_personals"] = notes

        informe_md = (
            f"# Informe de Seguiment Acadèmic - RAIA\n"
            f"Data de generació: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"- **Progrés global**: {progres_global}% ({nivell})\n"
            f"- **Apunts llegits**: {apunts_fets} de {len(apunts_df)}\n"
            f"- **Col·leccions d'exercicis**: {exerc_fets} de {len(exerc_df)}\n"
            f"- **Tests d'autoavaluació completats**: {tests_fets} (Millor nota: {hist['millor_nota_test']:.1f}/10)\n"
            f"- **Reptes de codi superats**: {reptes_fets} de 4\n\n"
            f"## Documents completats\n"
            + ("\n".join([f"- {r}" for r in sorted(completados)]) if completados else "- Cap document marcat encara.")
            + f"\n\n## Notes personals de l'estudiant\n{notes or 'Sense notes.'}\n"
        )
        st.download_button(
            "Descarregar el meu Informe d'Estudi i Notes (.md)",
            data=informe_md.encode("utf-8"),
            file_name="expedient_estudi_raia.md",
            mime="text/markdown",
            use_container_width=True,
            type="primary",
        )
