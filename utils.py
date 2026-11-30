import base64
import json
from pathlib import Path
import re
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

import pandas as pd
from pypdf import PdfReader
import streamlit as st

BASE = Path(__file__).parent
SECCIONES = {
    "apuntes": ("Apunts", ":material/menu_book:"),
    "ejercicios": ("Exercicis", ":material/assignment:"),
}
IGNORAR = {".gitkeep", ".DS_Store", "Thumbs.db"}

STOPWORDS = {
    "de", "la", "que", "el", "en", "y", "a", "los", "del", "se", "las", "por", "un", "para",
    "con", "no", "una", "su", "al", "lo", "como", "mas", "pero", "sus", "le", "ya",
    "o", "este", "si", "porque", "esta", "entre", "cuando", "muy", "sin", "sobre",
    "tambien", "me", "hasta", "hay", "donde", "quien", "desde", "todo", "nos",
    "durante", "todos", "uno", "les", "ni", "contra", "otros", "ese", "eso", "ante", "ellos",
    "e", "esto", "mi", "antes", "algunos", "unos", "yo", "otro", "otras",
    "otra", "tanto", "esa", "estos", "mucho", "quienes", "nada", "muchos", "cual",
    "poco", "ella", "estar", "estas", "algunas", "algo", "nosotros", "mis", "tu", "te",
    "ti", "tus", "ellas", "nosotras", "vosotros", "vosotras", "os", "esos", "esas",
    "ser", "es", "son", "sea", "sean", "sido", "tiene", "tienen", "tener", "puede", "pueden",
    "cada", "asi", "amb", "els", "les", "per", "una", "del", "dels", "com", "mes", "seu",
    "seva", "son", "esta", "aquest", "aquesta", "aquests", "aquestes", "quin", "quina",
    "quins", "quines", "quan", "on", "perque", "doncs", "pero", "tambe", "nomes",
    "the", "and", "for", "that", "with", "this", "from", "are", "was", "were", "have", "has",
    "hola", "explica", "explicame", "explica'm", "dime", "digues", "que", "cual", "como",
    "funciona", "serveix", "hacer", "hace", "fer", "fa", "puedo", "puc", "pot", "sobre",
    "entre", "diferencia", "resum", "resumen", "concepte", "concepto",
}


def normalizar(texto):
    """Elimina accents i passa a minúscules per a comparacions robustes."""
    s = str(texto).lower()
    return "".join(
        c for c in unicodedata.normalize("NFD", s)
        if unicodedata.category(c) != "Mn"
    )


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
            tipo = p.suffix.lower().lstrip(".") or "altre"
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
    """Indexa totes les pàgines de tots els PDFs d'apunts i exercicis."""
    df = escanear()
    fragmentos = []
    for r in df.itertuples():
        ruta_completa = BASE / r.ruta
        if r.tipo == "pdf" and ruta_completa.exists():
            paginas = extraer_paginas_pdf(r.ruta, ruta_completa.stat().st_mtime)
            for num_pag, texto in enumerate(paginas, 1):
                texto_limpio = re.sub(r"[ \t]+", " ", texto).strip()
                if len(texto_limpio) < 25:
                    continue
                fragmentos.append({
                    "seccion": r.seccion,
                    "tema": r.tema,
                    "titulo": r.titulo,
                    "fichero": r.fichero,
                    "ruta": r.ruta,
                    "pagina": num_pag,
                    "texto": texto_limpio,
                    "texto_norm": normalizar(texto_limpio),
                })
        elif r.tipo in ("txt", "md") and ruta_completa.exists():
            try:
                texto = ruta_completa.read_text(encoding="utf-8", errors="ignore").strip()
                if texto:
                    fragmentos.append({
                        "seccion": r.seccion,
                        "tema": r.tema,
                        "titulo": r.titulo,
                        "fichero": r.fichero,
                        "ruta": r.ruta,
                        "pagina": 1,
                        "texto": texto,
                        "texto_norm": normalizar(texto),
                    })
            except Exception:
                pass
    return fragmentos


def extraer_terminos_consulta(pregunta):
    """Extreu termes clau nets de la pregunta de l'usuari."""
    q_norm = normalizar(pregunta)
    tokens = re.findall(r"[a-z0-9_.\-]{2,}", q_norm)
    terminos = [t for t in tokens if t not in STOPWORDS and len(t) >= 2]
    return terminos


def buscar_contexto_relevante(pregunta, top_k=4):
    """
    Cerca als documents pujats a la web prioritzant pàgines on es defineix o resol el concepte.
    """
    fragmentos = obtener_fragmentos_corpus()
    if not fragmentos:
        return []

    terminos = extraer_terminos_consulta(pregunta)
    if not terminos:
        return []

    puntuados = []
    for f in fragmentos:
        txt_norm = f["texto_norm"]
        tit_norm = normalizar(f"{f['titulo']} {f['fichero']}")
        coincidencias_distintas = 0
        score = 0.0

        for tok in terminos:
            patron = rf"\b{re.escape(tok)}"
            apariciones = len(re.findall(patron, txt_norm))
            if apariciones > 0:
                coincidencias_distintas += 1
                peso_termino = 3.5 if len(tok) >= 5 else 2.0
                score += peso_termino + min(apariciones, 6) * 0.6

                # Bonificar pàgines que contenen definicions explícites ("tok es un...", "que es tok")
                if re.search(rf"\b{re.escape(tok)}\s+(es\s+un|es\s+una|es\s+el|es\s+la|permet|serveix|consisteix)", txt_norm):
                    score += 5.0
            if tok in tit_norm:
                score += 2.2

        if coincidencias_distintas == 0:
            continue

        ratio_cobertura = coincidencias_distintas / len(terminos)
        score = score * (0.5 + 0.5 * ratio_cobertura)

        if score >= 3.2 and (ratio_cobertura >= 0.34 or coincidencias_distintas >= 2):
            puntuados.append((score, f))

    puntuados.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in puntuados[:top_k]]


def buscar_en_internet(pregunta):
    """
    Consulta gratuïta a Internet (APIs obertes de Viquipèdia CA/ES/EN i DuckDuckGo)
    sense clau API quan la informació no es troba als documents de la web.
    """
    terminos = extraer_terminos_consulta(pregunta)
    consulta_limpia = " ".join(terminos) if terminos else pregunta.strip()
    resultados = []

    for q_try in [consulta_limpia, pregunta.strip()]:
        if not q_try:
            continue
        try:
            url_ddg = (
                "https://api.duckduckgo.com/?q="
                + urllib.parse.quote(q_try)
                + "&format=json&no_html=1&skip_disambig=1"
            )
            req = urllib.request.Request(url_ddg, headers={"User-Agent": "RAIA-AcademicPortal/3.0"})
            with urllib.request.urlopen(req, timeout=6) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                abstract = (data.get("AbstractText") or "").strip()
                if abstract:
                    resultados.append({
                        "titulo": data.get("Heading") or q_try,
                        "fuente": data.get("AbstractSource") or "DuckDuckGo Instant Answer",
                        "url": data.get("AbstractURL") or "https://duckduckgo.com",
                        "extracto": abstract,
                    })
                    break
        except Exception:
            pass

    for lang in ("ca", "es", "en"):
        if len(resultados) >= 3:
            break
        try:
            q_enc = urllib.parse.quote(consulta_limpia or pregunta)
            url_wiki = (
                f"https://{lang}.wikipedia.org/w/api.php?"
                f"action=query&prop=extracts&exintro=1&explaintext=1"
                f"&generator=search&gsrsearch={q_enc}&gsrlimit=2&format=json"
            )
            req = urllib.request.Request(url_wiki, headers={"User-Agent": "RAIA-AcademicPortal/3.0"})
            with urllib.request.urlopen(req, timeout=7) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                paginas = list(data.get("query", {}).get("pages", {}).values())
                paginas.sort(key=lambda p: p.get("index", 99))
                for p in paginas:
                    ext = (p.get("extract") or "").strip()
                    tit = p.get("title") or ""
                    if len(ext) > 60:
                        url_art = f"https://{lang}.wikipedia.org/wiki/{urllib.parse.quote(tit.replace(' ', '_'))}"
                        resultados.append({
                            "titulo": f"{tit} (Viquipèdia {lang.upper()})",
                            "fuente": f"Viquipèdia ({lang.upper()})",
                            "url": url_art,
                            "extracto": ext[:950],
                        })
        except Exception:
            pass

    return resultados


def consultar_ia_gratis(proveedor, api_key, modelo, mensajes):
    """Connecta amb Groq, Ollama local o Gemini seguint l'arquitectura dels apunts."""
    if proveedor.startswith("Ollama"):
        url = "http://127.0.0.1:11434/v1/chat/completions"
        payload = {
            "model": modelo or "llama3.2",
            "messages": mensajes,
            "temperature": 0.2,
        }
        headers = {"Content-Type": "application/json"}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]

    api_key = (api_key or "").strip()
    if not api_key:
        raise ValueError("No s'ha configurat cap clau API.")

    if proveedor.startswith("Groq"):
        url = "https://api.groq.com/openai/v1/chat/completions"
        payload = {
            "model": modelo or "llama-3.3-70b-versatile",
            "messages": mensajes,
            "temperature": 0.2,
            "max_tokens": 1200,
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "RAIA-Portal/3.0",
        }
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"]

    elif proveedor.startswith("Google Gemini"):
        modelo_gem = modelo or "gemini-2.5-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo_gem}:generateContent?key={api_key}"
        texto_completo = "\n\n".join([f"{m['role'].upper()}: {m['content']}" for m in mensajes])
        payload = {
            "contents": [{"parts": [{"text": texto_completo}]}],
            "generationConfig": {"temperature": 0.2},
        }
        headers = {"Content-Type": "application/json"}
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["candidates"][0]["content"]["parts"][0]["text"]

    raise ValueError("Proveïdor no suportat.")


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


def cabecera_universitaria(kicker, titulo, subtitulo, meta=""):
    """Renderitza una capçalera acadèmica moderna amb un banner arquitectònic estilitzat."""
    meta_html = f'<div class="uni-meta">{meta}</div>' if meta else ""
    kicker_html = f'<div class="uni-kicker">{kicker}</div>' if kicker else ""
    st.markdown(
        f"""
        <div class="uni-banner">
            <div class="uni-banner-grid"></div>
            <div class="uni-banner-content">
                {kicker_html}
                <h1>{titulo}</h1>
                <p>{subtitulo}</p>
                {meta_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def inyectar_css():
    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(180deg, #F1F5F9 0%, #F8FAFC 350px, #F8FAFC 100%);
        }
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3.5rem;
            max-width: 1260px;
        }
        h1, h2, h3, h4 {
            color: #0F172A;
            letter-spacing: -0.35px;
            font-weight: 700;
        }
        /* Banner acadèmic modern amb malla arquitectònica */
        .uni-banner {
            position: relative;
            background: linear-gradient(135deg, #0B192C 0%, #102C57 52%, #005A9C 100%);
            border-radius: 14px;
            padding: 2.1rem 2.4rem;
            margin-bottom: 1.6rem;
            color: #FFFFFF;
            overflow: hidden;
            box-shadow: 0 12px 28px -8px rgba(15, 23, 42, 0.25);
            border: 1px solid rgba(255, 255, 255, 0.12);
        }
        .uni-banner-grid {
            position: absolute;
            inset: 0;
            background-image:
                linear-gradient(to right, rgba(255,255,255,0.06) 1px, transparent 1px),
                linear-gradient(to bottom, rgba(255,255,255,0.06) 1px, transparent 1px);
            background-size: 32px 32px;
            mask-image: radial-gradient(ellipse at 80% 30%, black 20%, transparent 75%);
            pointer-events: none;
        }
        .uni-banner-content {
            position: relative;
            z-index: 2;
        }
        .uni-kicker {
            display: inline-block;
            font-size: 0.73rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #38BDF8;
            background: rgba(56, 189, 248, 0.12);
            border: 1px solid rgba(56, 189, 248, 0.3);
            padding: 4px 12px;
            border-radius: 999px;
            margin-bottom: 0.75rem;
        }
        .uni-banner h1 {
            font-size: 2.05rem !important;
            color: #FFFFFF !important;
            margin: 0 0 0.55rem 0 !important;
            line-height: 1.22;
        }
        .uni-banner p {
            color: #E2E8F0;
            font-size: 1rem;
            line-height: 1.55;
            margin: 0;
            max-width: 900px;
        }
        .uni-meta {
            margin-top: 1.1rem;
            padding-top: 0.8rem;
            border-top: 1px solid rgba(255, 255, 255, 0.14);
            font-size: 0.83rem;
            color: #BAE6FD;
            font-weight: 500;
        }
        /* Etiquetes tècniques */
        .upc-tag {
            display: inline-block;
            background: #F1F5F9;
            color: #1E293B;
            border: 1px solid #CBD5E1;
            padding: 3px 10px;
            border-radius: 6px;
            font-size: 0.74rem;
            font-weight: 600;
            letter-spacing: 0.02em;
            margin-right: 6px;
            margin-bottom: 6px;
        }
        .upc-tag-blue {
            display: inline-block;
            background: #E0F2FE;
            color: #0369A1;
            border: 1px solid #BAE6FD;
            padding: 3px 10px;
            border-radius: 6px;
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.03em;
            margin-right: 6px;
            margin-bottom: 6px;
        }
        .upc-tag-green {
            display: inline-block;
            background: #DCFCE7;
            color: #15803D;
            border: 1px solid #BBF7D0;
            padding: 3px 10px;
            border-radius: 6px;
            font-size: 0.74rem;
            font-weight: 700;
            margin-right: 6px;
            margin-bottom: 6px;
        }
        /* Mètriques amb estil de panell acadèmic */
        [data-testid="stMetric"] {
            background: #FFFFFF;
            border-radius: 12px;
            padding: 16px 20px;
            border: 1px solid #E2E8F0;
            border-top: 3px solid #005A9C;
            box-shadow: 0 4px 12px -4px rgba(15, 23, 42, 0.05);
            transition: transform 0.16s ease, box-shadow 0.16s ease;
        }
        [data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px -6px rgba(0, 90, 156, 0.14);
        }
        /* Targetes i contenidors amb micro-interacció */
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 12px !important;
            border-color: #E2E8F0 !important;
            background: #FFFFFF;
            box-shadow: 0 2px 8px -2px rgba(15, 23, 42, 0.04);
            transition: border-color 0.18s ease, box-shadow 0.18s ease;
        }
        [data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: #93C5FD !important;
            box-shadow: 0 8px 20px -6px rgba(0, 90, 156, 0.1);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def mostrar_pdf(ruta):
    datos = ruta.read_bytes()
    try:
        st.pdf(datos, height=740)
    except Exception:
        b64 = base64.b64encode(datos).decode()
        st.markdown(
            f'<iframe src="data:application/pdf;base64,{b64}" width="100%" height="740"></iframe>',
            unsafe_allow_html=True,
        )


def tarjeta(r):
    ruta = BASE / r.ruta
    completados = obtener_progreso()
    esta_hecho = r.ruta in completados

    with st.container(border=True):
        a, b, c = st.columns([4.8, 1.3, 1.3], vertical_alignment="center")
        badge = (
            '<span class="upc-tag-green">COMPLETAT</span>'
            if esta_hecho
            else '<span class="upc-tag">PENDENT</span>'
        )
        meta = f"{r.tipo.upper()} · {r.kb:,.0f} KB"
        if getattr(r, "paginas", 0) > 0:
            meta += f" · {r.paginas} pàg. · Lectura estimada: {r.minutos} min"
        a.markdown(
            f"{badge} **{r.titulo}**  \n:gray[{meta} · Fitxer: `{r.fichero}`]",
            unsafe_allow_html=True,
        )

        label_btn = "Desmarcar" if esta_hecho else "Marcar llegit"
        if b.button(
            label_btn,
            key=f"chk_{r.ruta}",
            use_container_width=True,
            type="primary" if esta_hecho else "secondary",
        ):
            alternar_completado(r.ruta)
            st.rerun()

        c.download_button(
            "Descarregar PDF",
            ruta.read_bytes(),
            file_name=r.fichero,
            key=f"d_{r.ruta}",
            use_container_width=True,
        )

        if r.tipo == "pdf":
            if st.toggle("Obrir visor interactiu del document", key=f"v_{r.ruta}"):
                mostrar_pdf(ruta)
        elif r.tipo in ("png", "jpg", "jpeg"):
            st.image(str(ruta))


def biblioteca(clave, descripcion):
    etiqueta, _ = SECCIONES[clave]
    cabecera_universitaria(
        kicker=f"REPOSITORI DOCUMENTAL · {etiqueta.upper()}",
        titulo=etiqueta,
        subtitulo=descripcion,
    )

    df = escanear()
    df = df[df.clave == clave]
    if df.empty:
        st.info(f"Encara no hi ha fitxers a la carpeta `{clave}/`.")
        return

    completados = obtener_progreso()
    hechos_seccion = sum(1 for r in df.ruta if r in completados)
    progreso_pct = hechos_seccion / len(df) if len(df) > 0 else 0.0

    col_p1, col_p2 = st.columns([4.5, 1], vertical_alignment="center")
    col_p1.progress(
        progreso_pct,
        text=f"Progrés de lectura a {etiqueta}: {hechos_seccion} de {len(df)} documents ({progreso_pct*100:.0f}%)",
    )
    if col_p2.button("Completar tots", key=f"all_{clave}", use_container_width=True):
        for r in df.ruta:
            completados.add(r)
        st.rerun()

    c1, c2 = st.columns([3.5, 1.5])
    q = c1.text_input("Filtrar per títol o tecnologia", key=f"q_{clave}", placeholder="Ex. FastAPI, Streamlit, Unity...")
    estado = c2.selectbox("Estat de lectura", ["Tots", "Pendents", "Completats"], key=f"e_{clave}")

    if q:
        df = df[df.titulo.str.contains(q, case=False, regex=False)]
    if estado == "Pendents":
        df = df[~df.ruta.isin(completados)]
    elif estado == "Completats":
        df = df[df.ruta.isin(completados)]

    st.caption(f"Mostrant {len(df)} document(s) disponibles")
    for nombre, grupo in df.groupby("tema", sort=False):
        if len(df.tema.unique()) > 1:
            st.subheader(nombre)
        for r in grupo.itertuples():
            tarjeta(r)
