import re

import streamlit as st

from utils import BASE, cabecera_universitaria, escanear, extraer_paginas_pdf

cabecera_universitaria(
    kicker="MOTOR D'INDEXACIÓ DOCUMENTAL",
    titulo="Buscador en los Documentos PDF",
    subtitulo=(
        "Localiza cualquier término técnico, función o estructura de código dentro del texto completo "
        "de todos los apuntes y colecciones de ejercicios."
    ),
)

q = st.text_input(
    "Término o instrucción a localizar",
    placeholder="Ej. UnityWebRequest, cache_resource, UploadFile, CORSMiddleware, BaseModel (mín. 3 caracteres)",
)
if len(q) >= 3:
    pdfs = escanear()
    pdfs = pdfs[pdfs.tipo == "pdf"]
    total = 0
    for r in pdfs.itertuples():
        textos = extraer_paginas_pdf(r.ruta, (BASE / r.ruta).stat().st_mtime)
        aciertos = []
        for n, t in enumerate(textos, 1):
            m = re.search(re.escape(q), t, re.IGNORECASE)
            if m:
                ini, fin = max(m.start() - 100, 0), min(m.end() + 100, len(t))
                frag = t[ini:fin].replace("\n", " ")
                frag_resaltado = re.sub(
                    f"({re.escape(q)})", r"**\1**", frag, flags=re.IGNORECASE
                )
                aciertos.append((n, frag_resaltado))
        if aciertos:
            total += len(aciertos)
            with st.expander(f"{r.seccion} · {r.titulo} (`{r.fichero}`) — {len(aciertos)} página(s) con coincidencias", expanded=True):
                for n, frag in aciertos[:12]:
                    st.markdown(f"- **Página {n}**: ...{frag}...")
    if total == 0:
        st.warning("No se han encontrado coincidencias exactas en los documentos PDF actuales.")
    else:
        st.caption(f"Se han localizado coincidencias en {total} página(s) del repositorio.")
