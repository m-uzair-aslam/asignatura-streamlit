import re

import streamlit as st

from utils import BASE, cabecera_universitaria, escanear, extraer_paginas_pdf

cabecera_universitaria(
    kicker="MOTOR D'INDEXACIÓ DOCUMENTAL",
    titulo="Cercador dins dels Documents PDF",
    subtitulo=(
        "Localitza qualsevol terme tècnic, funció o estructura de codi dins del text complet "
        "de tots els apunts i col·leccions d'exercicis."
    ),
)

q = st.text_input(
    "Terme o instrucció a localitzar",
    placeholder="Ex. UnityWebRequest, cache_resource, UploadFile, CORSMiddleware, BaseModel (mín. 3 caràcters)",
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
            with st.expander(f"{r.seccion} · {r.titulo} (`{r.fichero}`) — {len(aciertos)} pàgina(es) amb coincidències", expanded=True):
                for n, frag in aciertos[:12]:
                    st.markdown(f"- **Pàgina {n}**: ...{frag}...")
    if total == 0:
        st.warning("No s'han trobat coincidències exactes als documents PDF actuals.")
    else:
        st.caption(f"S'han localitzat coincidències en {total} pàgina(es) del repositori.")
