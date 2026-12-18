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

TEMES_VISUALS = {
    "Blau Tecnològic": {
        "primari": "#2563EB",
        "secundari": "#1D4ED8",
        "fons_fosc": "#0B132B",
        "accent": "#06B6D4",
        "vora": "#BAE6FD",
        "fons_suau": "#F0F9FF",
    },
    "Índigo Espacial": {
        "primari": "#7C3AED",
        "secundari": "#312E81",
        "fons_fosc": "#0F1026",
        "accent": "#818CF8",
        "vora": "#C7D2FE",
        "fons_suau": "#EEF2FF",
    },
    "Maragda Digital": {
        "primari": "#059669",
        "secundari": "#115E59",
        "fons_fosc": "#071C1A",
        "accent": "#2DD4BF",
        "vora": "#99F6E4",
        "fons_suau": "#F0FDFA",
    },
}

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
    q_norm = normalizar(pregunta)
    tokens = re.findall(r"[a-z0-9_.\-]{2,}", q_norm)
    return [t for t in tokens if t not in STOPWORDS and len(t) >= 2]


def buscar_contexto_relevante(pregunta, top_k=4):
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
            req = urllib.request.Request(url_ddg, headers={"User-Agent": "RAIA-AcademicPortal/4.0"})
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
            req = urllib.request.Request(url_wiki, headers={"User-Agent": "RAIA-AcademicPortal/4.0"})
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
            "User-Agent": "RAIA-Portal/4.0",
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


def obtener_historial_estudiant():
    if "historial_estudiant" not in st.session_state:
        st.session_state["historial_estudiant"] = {
            "tests_completats": 0,
            "millor_nota_test": 0.0,
            "reptes_codi_superats": set(),
            "simulacions_executades": 0,
            "consultes_ia": 0,
            "notes_personals": "",
        }
    return st.session_state["historial_estudiant"]


def alternar_completado(ruta, titulo=""):
    comp = obtener_progreso()
    if ruta in comp:
        comp.remove(ruta)
        st.toast(f"Document marcat com a pendent: {titulo or ruta}")
    else:
        comp.add(ruta)
        st.toast(f"Document completat i registrat al teu expedient: {titulo or ruta}")


def html_limpio(bloque_html):
    """Elimina la indentació de cada línia perquè Markdown no interpreti mai l'HTML com un bloc de codi."""
    lineas = [l.strip() for l in bloque_html.strip().splitlines() if l.strip()]
    return "\n".join(lineas)


def cabecera_universitaria(kicker, titulo, subtitulo, meta=""):
    """Renderitza una capçalera acadèmica moderna i dinàmica sense cap error d'indentació HTML."""
    meta_block = f'<div class="uni-meta">{meta}</div>' if meta else ""
    kicker_block = f'<div class="uni-kicker">{kicker}</div>' if kicker else ""
    html = html_limpio(
        f"""
        <div class="uni-banner">
        <div class="uni-banner-glow"></div>
        <div class="uni-banner-grid"></div>
        <div class="uni-banner-content">
        {kicker_block}
        <h1>{titulo}</h1>
        <p>{subtitulo}</p>
        {meta_block}
        </div>
        </div>
        """
    )
    st.markdown(html, unsafe_allow_html=True)


def avis_personalitzat(tipus, titol, missatge):
    """Renderitza un avís interactiu amb disseny d'alta qualitat en lloc de les alertes planes."""
    classes = {
        "exit": ("avis-card avis-exit", "VERIFICAT"),
        "info": ("avis-card avis-info", "INFORMACIÓ"),
        "alerta": ("avis-card avis-alerta", "ATENCIÓ"),
        "error": ("avis-card avis-error", "ERROR DETECTAT"),
    }
    cls, badge = classes.get(tipus, classes["info"])
    html = html_limpio(
        f"""
        <div class="{cls}">
        <div class="avis-header"><span class="avis-badge">{badge}</span><strong>{titol}</strong></div>
        <div class="avis-body">{missatge}</div>
        </div>
        """
    )
    st.markdown(html, unsafe_allow_html=True)


@st.dialog("Inspecció i Fitxa Tècnica del Document", width="large")
def modal_inspeccio_document(r_dict):
    ruta = BASE / r_dict["ruta"]
    st.markdown(
        html_limpio(
            f"""
            <div style="margin-bottom:0.8rem;">
            <span class="upc-tag-blue">{r_dict['seccion'].upper()}</span>
            <span class="upc-tag">{r_dict['paginas']} PÀGINES</span>
            <span class="upc-tag">{r_dict['palabras']:,} PARAULES</span>
            <span class="upc-tag">~{r_dict['minutos']} MIN LECTURA</span>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )
    st.subheader(r_dict["titulo"])
    st.caption(f"Fitxer original: `{r_dict['fichero']}` · Mida: {r_dict['kb']:,.1f} KB")

    if r_dict["tipo"] == "pdf" and ruta.exists():
        textos = extraer_paginas_pdf(r_dict["ruta"], ruta.stat().st_mtime)
        if textos:
            num_p = st.slider("Previsualitzar text extret de la pàgina:", 1, len(textos), 1)
            st.text_area(
                f"Contingut textual indexat (Pàgina {num_p} de {len(textos)})",
                value=textos[num_p - 1].strip(),
                height=210,
            )
        if st.checkbox("Carregar visor PDF gràfic complet dins d'aquesta finestra", value=False):
            mostrar_pdf(ruta)


def obtener_paleta_activa():
    nom_tema = st.session_state.get("tema_visual", "Blau Tecnològic")
    return TEMES_VISUALS.get(nom_tema, TEMES_VISUALS["Blau Tecnològic"])


def inyectar_css():
    """Sistema visual de la plataforma.

    Lenguaje inspirado en las webs de producto de Google: fondo claro con
    mucho aire, tipografía grande, degradados vivos azul-violeta-rosa,
    botones tipo píldora y tarjetas muy redondeadas con sombra profunda.
    """
    paleta = obtener_paleta_activa()
    primari = paleta["primari"]
    secundari = paleta["secundari"]
    fons_fosc = paleta["fons_fosc"]
    accent = paleta["accent"]
    vora = paleta["vora"]
    fons_suau = paleta["fons_suau"]

    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        --raia-primary: __PRIMARI__;
        --raia-secondary: __SECUNDARI__;
        --raia-dark: __FONS_FOSC__;
        --raia-accent: __ACCENT__;
        --raia-border: __VORA__;
        --raia-soft: __FONS_SUAU__;
        --raia-ink: #0B1220;
        --raia-muted: #5B6474;
        --raia-gradient: linear-gradient(92deg, #2563EB 0%, #7C3AED 48%, #DB2777 100%);
        --raia-shadow: 0 24px 60px -24px rgba(15, 23, 42, .28);
        --raia-shadow-soft: 0 10px 34px -14px rgba(15, 23, 42, .20);
    }

    html, body, [class*="css"], .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        color: var(--raia-ink);
        -webkit-font-smoothing: antialiased;
    }
    code, pre, .stCodeBlock { font-family: 'JetBrains Mono', monospace !important; }

    /* Fondo claro con auroras de color muy suaves */
    .stApp {
        background:
            radial-gradient(900px 520px at 88% -8%, rgba(124,58,237,.14), transparent 62%),
            radial-gradient(820px 500px at -8% 6%, rgba(37,99,235,.13), transparent 60%),
            radial-gradient(700px 460px at 55% 108%, rgba(219,39,119,.08), transparent 62%),
            #FAFAFC;
        background-attachment: fixed;
    }
    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 4.5rem;
        max-width: 1220px;
    }
    h1, h2, h3, h4 {
        color: var(--raia-ink);
        letter-spacing: -0.035em;
        font-weight: 800;
    }
    h2 { font-size: 2rem !important; line-height: 1.12 !important; margin-top: 2.4rem !important; }
    h3 { font-size: 1.35rem !important; }
    p, li { line-height: 1.65; }
    [data-testid="stCaptionContainer"] { color: var(--raia-muted) !important; }
    hr, [data-testid="stDivider"] { border-color: rgba(15,23,42,.08) !important; margin: 2.2rem 0 !important; }

    /* ---------- Hero / cabecera ---------- */
    @keyframes raiaGradient { 0% {background-position:0% 50%} 50% {background-position:100% 50%} 100% {background-position:0% 50%} }
    @keyframes raiaFadeUp { from {opacity:0; transform:translateY(16px)} to {opacity:1; transform:translateY(0)} }
    @keyframes raiaFloat { 0%,100% {transform:translateY(0)} 50% {transform:translateY(-10px)} }

    .uni-banner {
        position: relative;
        overflow: hidden;
        border-radius: 36px;
        padding: 3.6rem 3.4rem 3.2rem;
        margin-bottom: 2rem;
        color: #fff;
        background:
            radial-gradient(640px 340px at 92% -20%, rgba(219,39,119,.55), transparent 62%),
            radial-gradient(620px 380px at 8% 118%, rgba(6,182,212,.50), transparent 60%),
            linear-gradient(128deg, #0B1220 0%, __SECUNDARI__ 46%, #7C3AED 82%, #DB2777 118%);
        background-size: 180% 180%;
        animation: raiaGradient 16s ease infinite, raiaFadeUp .55s cubic-bezier(.16,1,.3,1) both;
        box-shadow: 0 34px 80px -28px rgba(76,29,149,.55);
        border: 1px solid rgba(255,255,255,.18);
    }
    .uni-banner-glow {
        position:absolute; top:-38%; right:-6%; width:460px; height:460px; border-radius:50%;
        background: radial-gradient(circle, rgba(255,255,255,.34), transparent 66%);
        filter: blur(6px); pointer-events:none; animation: raiaFloat 9s ease-in-out infinite;
    }
    .uni-banner-grid {
        position:absolute; inset:0; pointer-events:none;
        background-image: linear-gradient(to right, rgba(255,255,255,.055) 1px, transparent 1px),
                          linear-gradient(to bottom, rgba(255,255,255,.055) 1px, transparent 1px);
        background-size: 34px 34px;
        mask-image: radial-gradient(ellipse at 80% 20%, black 10%, transparent 72%);
    }
    .uni-banner-content { position:relative; z-index:2; max-width: 860px; }
    .uni-kicker {
        display:inline-flex; align-items:center; gap:.45rem;
        font-size:.72rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase;
        color:#fff; background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.32);
        backdrop-filter: blur(10px); padding:7px 16px; border-radius:999px; margin-bottom:1.25rem;
    }
    .uni-kicker::before { content:""; width:7px; height:7px; border-radius:50%; background:#34D399; box-shadow:0 0 0 5px rgba(52,211,153,.22); }
    .uni-banner h1 {
        font-size: clamp(2.5rem, 5.2vw, 4.15rem) !important;
        line-height: 1.02 !important; letter-spacing:-.045em !important;
        color:#fff !important; margin:0 0 1rem 0 !important; font-weight:900 !important;
    }
    .uni-banner p { color:rgba(241,245,249,.94); font-size:1.13rem; line-height:1.65; margin:0; max-width:760px; }
    .uni-meta {
        display:inline-block; margin-top:1.6rem; padding:9px 18px; border-radius:999px;
        background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.26);
        backdrop-filter: blur(10px); font-size:.86rem; font-weight:700; color:#fff;
    }

    /* ---------- Etiquetas ---------- */
    .upc-tag, .upc-tag-blue, .upc-tag-green, .upc-tag-amber {
        display:inline-block; padding:5px 13px; border-radius:999px;
        font-size:.71rem; font-weight:800; letter-spacing:.06em;
        margin-right:6px; margin-bottom:8px;
        transition: transform .16s ease, box-shadow .16s ease;
    }
    .upc-tag { background:#EEF2F7; color:#334155; border:1px solid #DCE3ED; }
    .upc-tag-blue { background:linear-gradient(92deg, rgba(37,99,235,.12), rgba(124,58,237,.12)); color:__PRIMARI__; border:1px solid __VORA__; }
    .upc-tag-green { background:#DCFCE7; color:#15803D; border:1px solid #86EFAC; }
    .upc-tag-amber { background:#FEF3C7; color:#B45309; border:1px solid #FDE68A; }
    .upc-tag:hover, .upc-tag-blue:hover, .upc-tag-green:hover, .upc-tag-amber:hover {
        transform:translateY(-1px); box-shadow:0 6px 14px -6px rgba(15,23,42,.28);
    }

    /* ---------- Avisos ---------- */
    .avis-card {
        border-radius:22px; padding:1.1rem 1.35rem; margin:.85rem 0;
        border:1px solid rgba(15,23,42,.08); background:rgba(255,255,255,.88);
        box-shadow:var(--raia-shadow-soft); animation:raiaFadeUp .4s ease both;
    }
    .avis-header { display:flex; align-items:center; gap:10px; margin-bottom:.35rem; font-size:.97rem; }
    .avis-badge { font-size:.66rem; font-weight:900; padding:3px 10px; border-radius:999px; letter-spacing:.08em; }
    .avis-body { font-size:.92rem; color:#334155; line-height:1.6; }
    .avis-exit { background:#F0FDF4; } .avis-exit .avis-badge { background:#DCFCE7; color:#047857; }
    .avis-info { background:__FONS_SUAU__; } .avis-info .avis-badge { background:#fff; color:__PRIMARI__; border:1px solid __VORA__; }
    .avis-alerta { background:#FFFBEB; } .avis-alerta .avis-badge { background:#FEF3C7; color:#B45309; }
    .avis-error { background:#FEF2F2; } .avis-error .avis-badge { background:#FEE2E2; color:#B91C1C; }

    /* ---------- Tarjetas y métricas ---------- */
    [data-testid="stMetric"] {
        background:rgba(255,255,255,.92); border:1px solid rgba(15,23,42,.07);
        border-radius:26px; padding:20px 22px; box-shadow:var(--raia-shadow-soft);
        transition:transform .22s cubic-bezier(.16,1,.3,1), box-shadow .22s ease;
        animation:raiaFadeUp .45s ease both;
    }
    [data-testid="stMetric"]:hover { transform:translateY(-5px); box-shadow:var(--raia-shadow); }
    [data-testid="stMetricValue"] {
        font-weight:900 !important; letter-spacing:-.04em;
        background:var(--raia-gradient); -webkit-background-clip:text; background-clip:text; color:transparent !important;
    }
    [data-testid="stMetricLabel"] { font-weight:700 !important; color:var(--raia-muted) !important; }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius:28px !important; border:1px solid rgba(15,23,42,.07) !important;
        background:rgba(255,255,255,.94); box-shadow:var(--raia-shadow-soft);
        padding:.35rem .35rem;
        transition:transform .22s cubic-bezier(.16,1,.3,1), box-shadow .22s ease, border-color .22s ease;
        animation:raiaFadeUp .45s ease both;
    }
    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform:translateY(-4px); border-color:__VORA__ !important; box-shadow:var(--raia-shadow);
    }

    /* ---------- Botones píldora ---------- */
    .stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
        position:relative; overflow:hidden; border-radius:999px !important;
        font-weight:750 !important; letter-spacing:-.01em !important;
        padding:.72rem 1.5rem !important; min-height:3rem; cursor:pointer;
        transition:transform .18s cubic-bezier(.16,1,.3,1), box-shadow .22s ease,
                   background-color .2s ease, border-color .2s ease, color .2s ease !important;
        will-change:transform;
    }
    .stButton > button::after, .stDownloadButton > button::after, .stFormSubmitButton > button::after {
        content:""; position:absolute; inset:0; pointer-events:none;
        background:linear-gradient(115deg, transparent 28%, rgba(255,255,255,.42) 50%, transparent 72%);
        transform:translateX(-130%); transition:transform .6s ease;
    }
    .stButton > button:hover::after, .stDownloadButton > button:hover::after,
    .stFormSubmitButton > button:hover::after { transform:translateX(130%); }
    .stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {
        transform:translateY(-2px) scale(1.012);
        box-shadow:0 18px 36px -14px rgba(76,29,149,.45) !important;
    }
    .stButton > button:active, .stDownloadButton > button:active, .stFormSubmitButton > button:active {
        transform:translateY(0) scale(.965); transition-duration:.06s !important;
        box-shadow:0 6px 16px -8px rgba(15,23,42,.35) !important;
    }
    .stButton > button:focus-visible, .stDownloadButton > button:focus-visible,
    .stFormSubmitButton > button:focus-visible { outline:3px solid __ACCENT__ !important; outline-offset:3px; }
    .stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
        background:var(--raia-gradient) !important; background-size:170% 170% !important;
        border:none !important; color:#fff !important;
        box-shadow:0 16px 34px -14px rgba(124,58,237,.65) !important;
    }
    .stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {
        background-position:92% 50% !important;
    }
    .stButton > button[kind="secondary"], .stDownloadButton > button,
    .stFormSubmitButton > button[kind="secondary"] {
        background:#fff !important; border:1.5px solid rgba(15,23,42,.14) !important; color:var(--raia-ink) !important;
    }
    .stButton > button[kind="secondary"]:hover, .stDownloadButton > button:hover,
    .stFormSubmitButton > button[kind="secondary"]:hover {
        border-color:transparent !important; color:#fff !important; background:#0B1220 !important;
    }
    .stButton > button:disabled, .stDownloadButton > button:disabled {
        opacity:.5; transform:none !important; box-shadow:none !important; cursor:not-allowed;
    }

    /* Enlaces de página como píldoras */
    [data-testid="stPageLink"] a {
        display:inline-flex !important; align-items:center; gap:.45rem;
        border-radius:999px !important; padding:.55rem 1.15rem !important;
        background:#0B1220 !important; color:#fff !important; font-weight:750 !important;
        border:1px solid #0B1220; text-decoration:none !important;
        transition:transform .18s ease, box-shadow .2s ease, background .2s ease !important;
    }
    [data-testid="stPageLink"] a:hover {
        transform:translateY(-2px); background:var(--raia-gradient) !important; border-color:transparent;
        box-shadow:0 16px 32px -14px rgba(124,58,237,.6);
    }
    [data-testid="stPageLink"] a p { color:#fff !important; font-weight:750 !important; }

    /* ---------- CTA del asistente IA ---------- */
    .chat-cta {
        position:relative; overflow:hidden; border-radius:32px; padding:2.2rem 2.4rem 1.4rem;
        color:#fff; margin:1.6rem 0 .4rem;
        background:
            radial-gradient(520px 280px at 95% -30%, rgba(219,39,119,.65), transparent 62%),
            radial-gradient(480px 300px at 0% 120%, rgba(6,182,212,.55), transparent 60%),
            linear-gradient(120deg, #111827, #4C1D95 55%, #9D174D);
        box-shadow:0 32px 70px -26px rgba(76,29,149,.6);
        animation:raiaFadeUp .5s ease both;
    }
    .chat-cta .chat-cta-kicker {
        display:inline-block; font-size:.7rem; font-weight:900; letter-spacing:.14em; text-transform:uppercase;
        background:rgba(255,255,255,.16); border:1px solid rgba(255,255,255,.3);
        padding:6px 14px; border-radius:999px; margin-bottom:.9rem;
    }
    .chat-cta h2 { color:#fff !important; margin:0 0 .55rem 0 !important; font-size:clamp(1.7rem,3.4vw,2.5rem) !important; }
    .chat-cta p { color:rgba(241,245,249,.94); font-size:1.02rem; max-width:720px; margin:0; }
    .chat-cta .chat-cta-prompts { margin-top:1rem; display:flex; flex-wrap:wrap; gap:.5rem; }
    .chat-cta .chat-cta-prompts span {
        font-size:.82rem; font-weight:650; color:#fff; background:rgba(255,255,255,.13);
        border:1px solid rgba(255,255,255,.26); border-radius:999px; padding:6px 13px;
    }

    /* ---------- Guía de instalación ---------- */
    .section-eyebrow {
        display:inline-block; font-size:.71rem; font-weight:900; letter-spacing:.14em; text-transform:uppercase;
        color:#7C3AED; background:linear-gradient(92deg, rgba(37,99,235,.1), rgba(219,39,119,.1));
        border:1px solid rgba(124,58,237,.22); padding:6px 14px; border-radius:999px; margin-bottom:.7rem;
    }
    .tool-head { display:flex; align-items:baseline; gap:.7rem; flex-wrap:wrap; margin-bottom:.35rem; }
    .tool-num {
        display:inline-flex; align-items:center; justify-content:center; width:2rem; height:2rem;
        border-radius:50%; color:#fff; font-weight:900; font-size:.95rem; background:var(--raia-gradient);
        box-shadow:0 10px 22px -10px rgba(124,58,237,.7); flex:0 0 auto; align-self:center;
    }

    /* ---------- Formularios ---------- */
    .stTextInput input, .stTextArea textarea, .stNumberInput input,
    .stDateInput input, [data-baseweb="select"] > div {
        border-radius:16px !important; border:1.5px solid rgba(15,23,42,.13) !important;
        background:#fff !important; padding:.65rem .9rem !important;
        transition:border-color .18s ease, box-shadow .18s ease !important;
    }
    .stTextInput input:hover, .stTextArea textarea:hover,
    .stNumberInput input:hover, [data-baseweb="select"] > div:hover { border-color:__VORA__ !important; }
    .stTextInput input:focus, .stTextArea textarea:focus,
    .stNumberInput input:focus, .stDateInput input:focus {
        border-color:#7C3AED !important; box-shadow:0 0 0 5px rgba(124,58,237,.16) !important; outline:none !important;
    }
    [data-baseweb="select"] > div:focus-within {
        border-color:#7C3AED !important; box-shadow:0 0 0 5px rgba(124,58,237,.16) !important;
    }
    .stTextInput label, .stSelectbox label, .stRadio label,
    .stCheckbox label, .stSlider label, .stTextArea label { font-weight:700 !important; color:#334155 !important; }

    [data-testid="stRadio"] [role="radiogroup"] label,
    [data-testid="stSegmentedControl"] button {
        border-radius:999px !important;
        transition:background-color .18s ease, color .18s ease, border-color .18s ease, transform .15s ease !important;
    }
    [data-testid="stRadio"] [role="radiogroup"] label:hover { background:__FONS_SUAU__; }
    [data-testid="stSegmentedControl"] button:hover { transform:translateY(-1px); }
    [data-testid="stSegmentedControl"] button[aria-checked="true"] {
        background:var(--raia-gradient) !important; color:#fff !important; border-color:transparent !important;
    }

    /* ---------- Pestanyes ---------- */
    [data-baseweb="tab-list"] { gap:8px; border-bottom:2px solid rgba(15,23,42,.08); flex-wrap:wrap; }
    [data-baseweb="tab"] {
        border-radius:999px !important; font-weight:750 !important; color:#64748B !important;
        padding:.55rem 1.15rem !important;
        transition:color .18s ease, background-color .18s ease, transform .15s ease !important;
    }
    [data-baseweb="tab"]:hover { color:#7C3AED !important; background:rgba(124,58,237,.08) !important; transform:translateY(-1px); }
    [data-baseweb="tab"][aria-selected="true"] { color:#fff !important; background:#0B1220 !important; }
    [data-baseweb="tab-highlight"] { background:transparent !important; height:0 !important; }

    /* ---------- Expanders ---------- */
    [data-testid="stExpander"] {
        border:1.5px solid rgba(15,23,42,.09) !important; border-radius:22px !important;
        background:rgba(255,255,255,.94); overflow:hidden; margin-bottom:.7rem;
        transition:border-color .18s ease, box-shadow .2s ease;
    }
    [data-testid="stExpander"]:hover { border-color:__VORA__ !important; box-shadow:var(--raia-shadow-soft); }
    [data-testid="stExpander"] summary { font-weight:750 !important; color:var(--raia-ink); padding:.9rem 1.1rem !important; }
    [data-testid="stExpander"] summary:hover { background:__FONS_SUAU__; color:#7C3AED; }

    /* ---------- Progrés i slider ---------- */
    [data-testid="stProgress"] > div > div > div {
        background:var(--raia-gradient) !important; background-size:200% 100% !important;
        animation:raiaGradient 3.5s ease infinite; border-radius:999px;
        transition:width .6s cubic-bezier(.16,1,.3,1);
    }
    [data-testid="stProgress"] > div > div { background:#E7EBF2 !important; border-radius:999px; }
    [data-testid="stSlider"] [role="slider"] {
        background:#7C3AED !important; border:3px solid #fff !important;
        box-shadow:0 4px 12px rgba(76,29,149,.4) !important; transition:transform .15s ease !important;
    }
    [data-testid="stSlider"] [role="slider"]:hover { transform:scale(1.22); }

    /* ---------- Navegació superior i barra lateral ---------- */
    [data-testid="stHeader"] {
        background:rgba(250,250,252,.78) !important;
        backdrop-filter:blur(16px) saturate(160%); -webkit-backdrop-filter:blur(16px) saturate(160%);
    }
    [data-testid="stTopNav"] a, [data-testid="stTopNavLink"] {
        border-radius:999px !important; font-weight:700 !important;
        transition:background-color .18s ease, color .18s ease, transform .15s ease !important;
    }
    [data-testid="stTopNav"] a:hover { background:rgba(124,58,237,.09) !important; color:#7C3AED !important; transform:translateY(-1px); }
    [data-testid="stTopNav"] a[aria-current="page"] {
        background:#0B1220 !important; color:#fff !important;
        box-shadow:0 12px 26px -14px rgba(15,23,42,.6);
    }
    [data-testid="stSidebar"] {
        background:linear-gradient(180deg, rgba(255,255,255,.96), __FONS_SUAU__) !important;
        border-right:1px solid rgba(15,23,42,.07);
    }
    [data-testid="stSidebarNav"] a {
        border-radius:999px !important; font-weight:650;
        transition:background-color .18s ease, color .18s ease, transform .15s ease !important;
    }
    [data-testid="stSidebarNav"] a:hover { background:rgba(124,58,237,.09) !important; color:#7C3AED !important; transform:translateX(3px); }
    [data-testid="stSidebarNav"] a[aria-current="page"] {
        background:#0B1220 !important; color:#fff !important; font-weight:800;
    }
    [data-testid="stSidebarNav"] a[aria-current="page"] p { color:#fff !important; }

    /* ---------- Taules, codi i xat ---------- */
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border-radius:22px !important; overflow:hidden; border:1px solid rgba(15,23,42,.08);
        box-shadow:var(--raia-shadow-soft);
    }
    .stCodeBlock {
        border-radius:20px !important; border:1px solid #1E293B;
        box-shadow:0 22px 44px -20px rgba(15,23,42,.55); overflow:hidden;
    }
    [data-testid="stChatMessage"] {
        border-radius:24px !important; border:1px solid rgba(15,23,42,.07);
        background:rgba(255,255,255,.95); box-shadow:var(--raia-shadow-soft);
        animation:raiaFadeUp .35s ease both; padding:1rem 1.15rem;
    }
    [data-testid="stChatInput"] {
        border-radius:999px !important; border:1.5px solid rgba(15,23,42,.13) !important;
        background:#fff; box-shadow:0 20px 44px -20px rgba(76,29,149,.4);
        transition:border-color .18s ease, box-shadow .18s ease;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color:#7C3AED !important;
        box-shadow:0 0 0 5px rgba(124,58,237,.16), 0 20px 44px -20px rgba(76,29,149,.4) !important;
    }
    [data-testid="stAlert"] { border-radius:22px !important; border:1px solid rgba(15,23,42,.07); animation:raiaFadeUp .35s ease both; }
    [data-testid="stToast"] {
        border-radius:20px !important; box-shadow:var(--raia-shadow) !important; border-left:5px solid #7C3AED;
    }

    .stMarkdown a {
        color:#7C3AED; font-weight:700; text-decoration:none;
        background-image:linear-gradient(92deg,#2563EB,#DB2777);
        background-size:0% 2px; background-repeat:no-repeat; background-position:0 100%;
        transition:background-size .28s ease;
    }
    .stMarkdown a:hover { background-size:100% 2px; }

    ::-webkit-scrollbar { width:10px; height:10px; }
    ::-webkit-scrollbar-track { background:transparent; }
    ::-webkit-scrollbar-thumb { background:#C7CEDD; border-radius:999px; border:2px solid #FAFAFC; }
    ::-webkit-scrollbar-thumb:hover { background:#7C3AED; }
    ::selection { background:rgba(124,58,237,.28); }

    @media (max-width: 640px) {
        .uni-banner { padding:2.1rem 1.5rem; border-radius:28px; }
        .chat-cta { padding:1.7rem 1.4rem 1.1rem; border-radius:26px; }
        .block-container { padding-left:1rem; padding-right:1rem; padding-top:1.2rem; }
        h2 { font-size:1.55rem !important; }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration:.01ms !important; animation-iteration-count:1 !important;
            transition-duration:.01ms !important;
        }
    }
    </style>
    """
    css = (
        css.replace("__PRIMARI__", primari)
        .replace("__SECUNDARI__", secundari)
        .replace("__FONS_FOSC__", fons_fosc)
        .replace("__ACCENT__", accent)
        .replace("__VORA__", vora)
        .replace("__FONS_SUAU__", fons_suau)
    )
    st.markdown(html_limpio(css), unsafe_allow_html=True)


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
        a, b, c, d = st.columns([4.2, 1.2, 1.2, 1.2], vertical_alignment="center")
        badge = (
            '<span class="upc-tag-green">COMPLETAT</span>'
            if esta_hecho
            else '<span class="upc-tag">PENDENT</span>'
        )
        meta = f"{r.tipo.upper()} · {r.kb:,.0f} KB"
        if getattr(r, "paginas", 0) > 0:
            meta += f" · {r.paginas} pàg. · ~{r.minutos} min lectura"
        a.markdown(
            f"{badge} **{r.titulo}**  \n:gray[{meta} · Fitxer: `{r.fichero}`]",
            unsafe_allow_html=True,
        )

        if b.button("Fitxa ràpida", key=f"mod_{r.ruta}", use_container_width=True):
            modal_inspeccio_document(r._asdict())

        label_btn = "Desmarcar" if esta_hecho else "Marcar llegit"
        if c.button(
            label_btn,
            key=f"chk_{r.ruta}",
            use_container_width=True,
            type="primary" if esta_hecho else "secondary",
        ):
            alternar_completado(r.ruta, r.titulo)
            st.rerun()

        d.download_button(
            "Descarregar",
            ruta.read_bytes(),
            file_name=r.fichero,
            key=f"d_{r.ruta}",
            use_container_width=True,
        )

        if r.tipo == "pdf":
            if st.toggle("Desplegar visor PDF complet en aquesta pàgina", key=f"v_{r.ruta}"):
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
        st.toast(f"Tots els documents de {etiqueta} s'han marcat com a completats.")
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

    st.caption(f"Mostrant {len(df)} document(s) disponibles · Prem «Fitxa ràpida» per obrir la finestra emergent d'inspecció")
    for nombre, grupo in df.groupby("tema", sort=False):
        if len(df.tema.unique()) > 1:
            st.subheader(nombre)
        for r in grupo.itertuples():
            tarjeta(r)
