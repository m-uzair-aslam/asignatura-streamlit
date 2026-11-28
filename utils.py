import base64
from collections import Counter
import json
from pathlib import Path
import re
import urllib.error
import urllib.request

import pandas as pd
from pypdf import PdfReader
import streamlit as st

BASE = Path(__file__).parent
SECCIONES = {
    "apuntes": ("Apuntes", ":material/menu_book:"),
    "ejercicios": ("Ejercicios", ":material/edit_note:"),
}
IGNORAR = {".gitkeep", ".DS_Store", "Thumbs.db"}

STOPWORDS = {
    "de", "la", "que", "el", "en", "y", "a", "los", "del", "se", "las", "por", "un", "para",
    "con", "no", "una", "su", "al", "lo", "como", "más", "mas", "pero", "sus", "le", "ya",
    "o", "este", "sí", "si", "porque", "esta", "entre", "cuando", "muy", "sin", "sobre",
    "también", "tambien", "me", "hasta", "hay", "donde", "quien", "desde", "todo", "nos",
    "durante", "todos", "uno", "les", "ni", "contra", "otros", "ese", "eso", "ante", "ellos",
    "e", "esto", "mí", "mi", "antes", "algunos", "qué", "que", "unos", "yo", "otro", "otras",
    "otra", "él", "el", "tanto", "esa", "estos", "mucho", "quienes", "nada", "muchos", "cual",
    "poco", "ella", "estar", "estas", "algunas", "algo", "nosotros", "mi", "mis", "tú", "te",
    "ti", "tu", "tus", "ellas", "nosotras", "vosotros", "vosotras", "os", "mío", "mía",
    "míos", "mías", "tuyo", "tuya", "tuyos", "tuyas", "suyo", "suya", "suyos", "suyas",
    "nuestro", "nuestra", "nuestros", "nuestras", "vuestro", "vuestra", "vuestros", "vuestras",
    "esos", "esas", "estoy", "estás", "está", "estamos", "estáis", "están", "esté", "estés",
    "estemos", "estéis", "estén", "estaré", "estarás", "estará", "estaremos", "estaréis",
    "estarán", "estaría", "estarías", "estaríamos", "estaríais", "estarían", "estaba",
    "estabas", "estábamos", "estabais", "estaban", "estuve", "estuviste", "estuvo",
    "estuvimos", "estuvisteis", "estuvieron", "era", "eras", "éramos", "erais", "eran",
    "fui", "fuiste", "fue", "fuimos", "fuisteis", "fueron", "ser", "es", "son", "sea",
    "sean", "sido", "tiene", "tienen", "tener", "puede", "pueden", "cada", "así", "asi",
    "amb", "els", "les", "per", "una", "del", "dels", "que", "com", "més", "mes", "seu",
    "seva", "són", "son", "està", "esta", "aquest", "aquesta", "aquests", "aquestes",
    "the", "and", "for", "that", "with", "this", "from", "are", "was", "were", "have", "has",
}


def nat(texto):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(texto))]


def bonito(texto):
    t = re.sub(r"[_\-]+", " ", str(texto)).strip()
    return t[:1].upper() + t[1:]


@st.cache_data(show_spinner=False)
def extraer_paginas_pdf(ruta_rel, mtime):
    ruta = BASE / ruta_rel
    try:
        lector = PdfReader(ruta)
        return [(p.extract_text() or "") for p in lector.pages]
    except Exception:
        return []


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
            ruta_rel = p.relative_to(BASE).as_posix()
            tipo = p.suffix.lower().lstrip(".") or "otro"
            kb = round(p.stat().st_size / 1024, 1)

            num_paginas = 0
            palabras = 0
            if tipo == "pdf":
                textos = extraer_paginas_pdf(ruta_rel, p.stat().st_mtime)
                num_paginas = len(textos)
                palabras = sum(len(t.split()) for t in textos)
            elif tipo in ("txt", "md"):
                try:
                    txt = p.read_text(encoding="utf-8", errors="ignore")
                    num_paginas = 1
                    palabras = len(txt.split())
                except Exception:
                    pass

            min_lectura = max(1, round(palabras / 200)) if palabras > 0 else 1

            filas.append({
                "clave": clave,
                "seccion": etiqueta,
                "tema": tema,
                "titulo": bonito(p.stem),
                "fichero": p.name,
                "tipo": tipo,
                "kb": kb,
                "paginas": num_paginas,
                "palabras": palabras,
                "minutos": min_lectura,
                "ruta": ruta_rel,
            })
    filas.sort(key=lambda r: (nat(r["clave"]), nat(r["tema"]), nat(r["fichero"])))
    cols = [
        "clave", "seccion", "tema", "titulo", "fichero",
        "tipo", "kb", "paginas", "palabras", "minutos", "ruta",
    ]
    return pd.DataFrame(filas, columns=cols)


@st.cache_data(ttl=60, show_spinner=False)
def obtener_fragmentos_corpus():
    """Devuelve todos los fragmentos de texto de los PDFs para RAG y análisis."""
    df = escanear()
    fragmentos = []
    for r in df.itertuples():
        ruta_completa = BASE / r.ruta
        if r.tipo == "pdf" and ruta_completa.exists():
            paginas = extraer_paginas_pdf(r.ruta, ruta_completa.stat().st_mtime)
            for num_pag, texto in enumerate(paginas, 1):
                texto_limpio = re.sub(r"\s+", " ", texto).strip()
                if not texto_limpio:
                    continue
                # Dividir páginas largas en bloques de ~700 caracteres
                paso = 650
                for ini in range(0, len(texto_limpio), paso):
                    trozo = texto_limpio[ini : ini + 850]
                    if len(trozo) > 40:
                        fragmentos.append({
                            "seccion": r.seccion,
                            "tema": r.tema,
                            "titulo": r.titulo,
                            "ruta": r.ruta,
                            "pagina": num_pag,
                            "texto": trozo,
                        })
        elif r.tipo in ("txt", "md") and ruta_completa.exists():
            try:
                texto = ruta_completa.read_text(encoding="utf-8", errors="ignore")
                texto_limpio = re.sub(r"\s+", " ", texto).strip()
                if texto_limpio:
                    fragmentos.append({
                        "seccion": r.seccion,
                        "tema": r.tema,
                        "titulo": r.titulo,
                        "ruta": r.ruta,
                        "pagina": 1,
                        "texto": texto_limpio[:1000],
                    })
            except Exception:
                pass
    return fragmentos


@st.cache_data(ttl=60, show_spinner=False)
def top_conceptos_clave(top_n=20):
    """Extrae los términos más frecuentes de todo el material."""
    fragmentos = obtener_fragmentos_corpus()
    contador = Counter()
    for f in fragmentos:
        tokens = re.findall(r"\b[a-záéíóúüñç]{4,}\b", f["texto"].lower())
        for tok in tokens:
            if tok not in STOPWORDS:
                contador[tok] += 1
    return contador.most_common(top_n)


def buscar_contexto_relevante(pregunta, top_k=5):
    """Busca los fragmentos del material más relevantes para responder una pregunta."""
    fragmentos = obtener_fragmentos_corpus()
    if not fragmentos:
        return []
    tokens_q = [
        t for t in re.findall(r"\b[a-záéíóúüñç0-9]{3,}\b", pregunta.lower())
        if t not in STOPWORDS
    ]
    if not tokens_q:
        tokens_q = re.findall(r"\b\w{2,}\b", pregunta.lower())

    puntuados = []
    for f in fragmentos:
        txt_low = f["texto"].lower()
        tit_low = f"{f['tema']} {f['titulo']}".lower()
        score = 0.0
        for tok in tokens_q:
            apariciones = txt_low.count(tok)
            if apariciones > 0:
                score += 2.5 + min(apariciones, 5) * 0.7
            if tok in tit_low:
                score += 3.0
        if score > 0:
            puntuados.append((score, f))

    puntuados.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in puntuados[:top_k]]


def obtener_progreso():
    if "completados" not in st.session_state:
        st.session_state["completados"] = set()
    return st.session_state["completados"]


def alternar_completado(ruta):
    comp = obtener_progreso()
    if ruta in comp:
        comp.remove(ruta)
    else:
        comp.add(ruta)


def consultar_ia_gratis(proveedor, api_key, modelo, mensajes):
    """Conecta con APIs gratuitas (Groq, Google Gemini o HuggingFace) sin dependencias extra."""
    api_key = (api_key or "").strip()
    if not api_key:
        raise ValueError("Falta la clave API.")

    if proveedor == "Groq (Llama 3 / Mixtral - Gratis)":
        url = "https://api.groq.com/openai/v1/chat/completions"
        payload = {
            "model": modelo or "llama-3.3-70b-versatile",
            "messages": mensajes,
            "temperature": 0.3,
            "max_tokens": 1024,
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "RAIA-Streamlit/2.0",
        }
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]

    elif proveedor == "HuggingFace Serverless (Qwen / Llama - Gratis)":
        modelo_hf = modelo or "Qwen/Qwen2.5-72B-Instruct"
        url = f"https://router.huggingface.co/hf-inference/models/{modelo_hf}/v1/chat/completions"
        payload = {
            "model": modelo_hf,
            "messages": mensajes,
            "temperature": 0.3,
            "max_tokens": 900,
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "RAIA-Streamlit/2.0",
        }
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]

    elif proveedor == "Google Gemini (Gemini 2.5 Flash - Gratis)":
        modelo_gem = modelo or "gemini-2.5-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo_gem}:generateContent?key={api_key}"
        texto_completo = "\n\n".join(
            [f"{m['role'].upper()}: {m['content']}" for m in mensajes]
        )
        payload = {
            "contents": [{"parts": [{"text": texto_completo}]}],
            "generationConfig": {"temperature": 0.3},
        }
        headers = {"Content-Type": "application/json"}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["candidates"][0]["content"]["parts"][0]["text"]

    raise ValueError("Proveedor no soportado.")


def inyectar_css():
    st.markdown(
        """
        <style>
        /* Fondo general con toque luminoso AR/AI */
        .stApp {
            background: radial-gradient(circle at 95% 5%, rgba(6, 182, 212, 0.08) 0%, transparent 35%),
                        radial-gradient(circle at 5% 15%, rgba(99, 102, 241, 0.08) 0%, transparent 40%),
                        #F8FAFC;
        }
        .block-container {
            padding-top: 1.8rem;
            max-width: 1240px;
        }
        h1, h2, h3 {
            letter-spacing: -0.4px;
            font-weight: 700;
        }
        /* Banner Hero AR + IA */
        .raia-hero {
            background: linear-gradient(135deg, #1E1B4B 0%, #312E81 45%, #4F46E5 75%, #06B6D4 100%);
            color: #FFFFFF;
            padding: 2.2rem 2.4rem;
            border-radius: 20px;
            box-shadow: 0 12px 30px -10px rgba(79, 70, 229, 0.35);
            margin-bottom: 1.5rem;
            position: relative;
            overflow: hidden;
            border: 1px solid rgba(255, 255, 255, 0.18);
        }
        .raia-hero h1 {
            color: #FFFFFF !important;
            font-size: 2.1rem;
            margin: 0.3rem 0 0.6rem 0;
            line-height: 1.2;
        }
        .raia-hero p {
            color: rgba(241, 245, 249, 0.92);
            font-size: 1.02rem;
            max-width: 780px;
            margin-bottom: 1rem;
        }
        .raia-badge {
            display: inline-block;
            background: rgba(255, 255, 255, 0.16);
            backdrop-filter: blur(8px);
            color: #E0F2FE;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.4px;
            margin-right: 6px;
            margin-bottom: 6px;
            border: 1px solid rgba(255, 255, 255, 0.22);
        }
        .raia-chip {
            display: inline-block;
            background: linear-gradient(135deg, #EEF2FF 0%, #E0F2FE 100%);
            color: #3730A3;
            padding: 5px 13px;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 600;
            margin: 3px 5px 3px 0;
            border: 1px solid #C7D2FE;
        }
        /* Tarjetas de métricas estilo Glassmorphism */
        [data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.88);
            backdrop-filter: blur(10px);
            border-radius: 16px;
            padding: 16px 20px;
            border: 1px solid rgba(99, 102, 241, 0.16);
            border-left: 5px solid #4F46E5;
            box-shadow: 0 4px 15px -3px rgba(15, 23, 42, 0.05);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }
        [data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 22px -5px rgba(79, 70, 229, 0.14);
        }
        /* Contenedores con borde redondeado y sombra suave */
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 16px !important;
            border-color: rgba(99, 102, 241, 0.18) !important;
            background: rgba(255, 255, 255, 0.85);
            box-shadow: 0 4px 14px -4px rgba(15, 23, 42, 0.04);
        }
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
    completados = obtener_progreso()
    esta_hecho = r.ruta in completados

    with st.container(border=True):
        a, b, c = st.columns([4.6, 1.3, 1.3], vertical_alignment="center")
        icono_estado = "✅" if esta_hecho else "📄"
        meta = f"{r.tipo.upper()} · {r.kb:,.0f} KB"
        if getattr(r, "paginas", 0) > 0:
            meta += f" · {r.paginas} pág. · ~{r.minutos} min lectura"
        a.markdown(f"**{icono_estado} {r.titulo}**  \n:gray[{meta}]")

        label_btn = "Completado" if esta_hecho else "Marcar leído"
        if b.button(
            label_btn,
            key=f"chk_{r.ruta}",
            use_container_width=True,
            type="primary" if esta_hecho else "secondary",
        ):
            alternar_completado(r.ruta)
            st.toast(
                f"{'🎉 Marcado como completado' if not esta_hecho else '↩️ Desmarcado'}: {r.titulo}"
            )
            st.rerun()

        c.download_button(
            "Descargar",
            ruta.read_bytes(),
            file_name=r.fichero,
            key=f"d_{r.ruta}",
            use_container_width=True,
        )

        if r.tipo == "pdf":
            if st.toggle("Visor AR/PDF interactivo", key=f"v_{r.ruta}"):
                mostrar_pdf(ruta)
        elif r.tipo in ("png", "jpg", "jpeg"):
            st.image(str(ruta))


def biblioteca(clave, descripcion):
    etiqueta, _ = SECCIONES[clave]
    banner = BASE / "assets" / f"{clave}.png"
    if banner.exists():
        st.image(str(banner))

    st.markdown(
        f"""
        <div class="raia-hero" style="padding: 1.5rem 2rem;">
            <span class="raia-badge">MÓDULO DE APRENDIZAJE</span>
            <span class="raia-badge">RAIA · UPC</span>
            <h1>{etiqueta}</h1>
            <p style="margin-bottom:0;">{descripcion}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    df = escanear()
    df = df[df.clave == clave]
    if df.empty:
        st.info(
            f"Todavía no hay ficheros en la carpeta `{clave}/`. "
            "En cuanto añadas documentos PDF o imágenes, aparecerán aquí automáticamente."
        )
        return

    completados = obtener_progreso()
    hechos_seccion = sum(1 for r in df.ruta if r in completados)
    progreso_pct = hechos_seccion / len(df) if len(df) > 0 else 0.0

    col_p1, col_p2 = st.columns([4, 1], vertical_alignment="center")
    col_p1.progress(
        progreso_pct,
        text=f"Progreso en {etiqueta}: {hechos_seccion} de {len(df)} completados ({progreso_pct*100:.0f}%)",
    )
    if col_p2.button("Marcar todos", key=f"all_{clave}", use_container_width=True):
        for r in df.ruta:
            completados.add(r)
        st.rerun()

    c1, c2, c3, c4 = st.columns([3, 2, 1.5, 1.5])
    q = c1.text_input("Filtrar por título", key=f"q_{clave}", placeholder="Ej. Tracking, SLAM, Redes...")
    tema = c2.selectbox("Tema", ["Todos"] + sorted(df.tema.unique(), key=nat), key=f"t_{clave}")
    tipo = c3.selectbox("Formato", ["Todos"] + sorted(df.tipo.unique()), key=f"x_{clave}")
    estado = c4.selectbox("Estado", ["Todos", "Pendientes", "Completados"], key=f"e_{clave}")

    if q:
        df = df[df.titulo.str.contains(q, case=False, regex=False)]
    if tema != "Todos":
        df = df[df.tema == tema]
    if tipo != "Todos":
        df = df[df.tipo == tipo]
    if estado == "Pendientes":
        df = df[~df.ruta.isin(completados)]
    elif estado == "Completados":
        df = df[df.ruta.isin(completados)]

    st.caption(f"Mostrando **{len(df)}** documento(s)")
    for nombre, grupo in df.groupby("tema", sort=False):
        st.subheader(f"📂 {nombre}")
        for r in grupo.itertuples():
            tarjeta(r)
