import base64
import re
from pathlib import Path

import pandas as pd
import streamlit as st

BASE = Path(__file__).parent
SECCIONES = {
    "apuntes": ("Apuntes", ":material/menu_book:"),
    "ejercicios": ("Ejercicios", ":material/edit_note:"),
}
IGNORAR = {".gitkeep", ".DS_Store", "Thumbs.db"}


def nat(texto):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(texto))]


def bonito(texto):
    t = re.sub(r"[_\-]+", " ", str(texto)).strip()
    return t[:1].upper() + t[1:]


@st.cache_data(ttl=30, show_spinner=False)
def escanear():
    filas = []
    for clave, (etiqueta, _) in SECCIONES.items():
        raiz = BASE / clave
        if not raiz.is_dir():
            continue
        for p in raiz.rglob("*"):
            if not p.is_file() or p.name in IGNORAR or p.name.startswith("."):
                continue
            rel = p.relative_to(raiz)
            tema = bonito(rel.parts[0]) if len(rel.parts) > 1 else "General"
            filas.append({
                "clave": clave, "seccion": etiqueta, "tema": tema,
                "titulo": bonito(p.stem), "fichero": p.name,
                "tipo": p.suffix.lower().lstrip(".") or "otro",
                "kb": round(p.stat().st_size / 1024, 1),
                "ruta": p.relative_to(BASE).as_posix(),
            })
    filas.sort(key=lambda r: (nat(r["clave"]), nat(r["tema"]), nat(r["fichero"])))
    cols = ["clave", "seccion", "tema", "titulo", "fichero", "tipo", "kb", "ruta"]
    return pd.DataFrame(filas, columns=cols)


def inyectar_css():
    st.markdown(
        """
        <style>
        [data-testid="stMetric"] {background:#EEF3F8; border-radius:12px;
            padding:14px 18px; border-left:5px solid #1F4E79;}
        h1, h2, h3 {letter-spacing:-0.3px;}
        .block-container {padding-top:2rem; max-width:1200px;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def mostrar_pdf(ruta):
    datos = ruta.read_bytes()
    try:
        st.pdf(datos, height=720)
    except Exception:
        b64 = base64.b64encode(datos).decode()
        st.markdown(
            f'<iframe src="data:application/pdf;base64,{b64}" width="100%" height="720"></iframe>',
            unsafe_allow_html=True,
        )


def tarjeta(r):
    ruta = BASE / r.ruta
    with st.container(border=True):
        a, b = st.columns([5, 1.4], vertical_alignment="center")
        a.markdown(f"**{r.titulo}**  \n:gray[{r.tipo.upper()} · {r.kb:,.0f} KB]")
        b.download_button("Descargar", ruta.read_bytes(), file_name=r.fichero, key=f"d_{r.ruta}")
        if r.tipo == "pdf":
            if st.toggle("Ver en pantalla", key=f"v_{r.ruta}"):
                mostrar_pdf(ruta)
        elif r.tipo in ("png", "jpg", "jpeg"):
            st.image(str(ruta))


def biblioteca(clave, descripcion):
    etiqueta, _ = SECCIONES[clave]
    banner = BASE / "assets" / f"{clave}.png"
    if banner.exists():
        st.image(str(banner))
    st.title(etiqueta)
    st.caption(descripcion)
    df = escanear()
    df = df[df.clave == clave]
    if df.empty:
        st.info("Todavía no hay material en esta sección.")
        return
    c1, c2, c3 = st.columns([3, 2, 2])
    q = c1.text_input("Buscar por nombre", key=f"q_{clave}")
    tema = c2.selectbox("Tema", ["Todos"] + sorted(df.tema.unique(), key=nat), key=f"t_{clave}")
    tipo = c3.selectbox("Tipo", ["Todos"] + sorted(df.tipo.unique()), key=f"x_{clave}")
    if q:
        df = df[df.titulo.str.contains(q, case=False, regex=False)]
    if tema != "Todos":
        df = df[df.tema == tema]
    if tipo != "Todos":
        df = df[df.tipo == tipo]
    st.write(f"{len(df)} documento(s) encontrados")
    for nombre, grupo in df.groupby("tema", sort=False):
        st.subheader(nombre)
        for r in grupo.itertuples():
            tarjeta(r)