import re

import streamlit as st

from utils import BASE, escanear, extraer_paginas_pdf

st.markdown(
    """
    <div class="raia-hero" style="padding: 1.5rem 2rem;">
        <span class="raia-badge">MOTOR DE BÚSQUEDA FULL-TEXT</span>
        <span class="raia-badge">INDEXACIÓN PDF</span>
        <h1>🔎 Buscar dentro de los Documentos</h1>
        <p style="margin-bottom:0;">
            Localiza al instante cualquier concepto, fórmula o término técnico dentro del texto de todos los PDFs.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

q = st.text_input("Palabra o frase a buscar", placeholder="Ej. SLAM, homografía, calibración, red neuronal (mín. 3 caracteres)")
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
                ini, fin = max(m.start() - 90, 0), min(m.end() + 90, len(t))
                frag = t[ini:fin].replace("\n", " ")
                frag_resaltado = re.sub(
                    f"({re.escape(q)})", r"**\1**", frag, flags=re.IGNORECASE
                )
                aciertos.append((n, frag_resaltado))
        if aciertos:
            total += len(aciertos)
            with st.expander(f"📄 {r.seccion} · {r.titulo} ({len(aciertos)} página(s) con coincidencias)", expanded=True):
                for n, frag in aciertos[:10]:
                    st.markdown(f"- **Página {n}**: «…{frag}…»")
    if total == 0:
        st.warning("No se encontraron coincidencias exactas en los PDFs actuales.")
    else:
        st.success(f"Se encontraron coincidencias en **{total}** página(s).")
