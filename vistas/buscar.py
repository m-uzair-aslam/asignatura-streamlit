import re

import streamlit as st
from pypdf import PdfReader

from utils import BASE, escanear

st.title("Buscar en los documentos")
st.caption("Busca una palabra o frase dentro del texto de todos los PDF.")


@st.cache_data(show_spinner="Leyendo PDF…")
def paginas(ruta, mtime):
    lector = PdfReader(BASE / ruta)
    return [(p.extract_text() or "") for p in lector.pages]


q = st.text_input("Palabra o frase", placeholder="Mínimo 3 caracteres")
if len(q) >= 3:
    pdfs = escanear()
    pdfs = pdfs[pdfs.tipo == "pdf"]
    total = 0
    for r in pdfs.itertuples():
        textos = paginas(r.ruta, (BASE / r.ruta).stat().st_mtime)
        aciertos = []
        for n, t in enumerate(textos, 1):
            m = re.search(re.escape(q), t, re.IGNORECASE)
            if m:
                ini, fin = max(m.start() - 80, 0), min(m.end() + 80, len(t))
                aciertos.append((n, t[ini:fin].replace("\n", " ")))
        if aciertos:
            total += len(aciertos)
            with st.expander(f"{r.seccion} · {r.titulo} ({len(aciertos)} páginas)"):
                for n, frag in aciertos[:10]:
                    st.markdown(f"**Página {n}**: …{frag}…")
    st.caption(f"{total} página(s) con coincidencias.")