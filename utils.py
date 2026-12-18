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
        "primari": "#0284C7",
        "secundari": "#1E3A8A",
        "fons_fosc": "#0B132B",
        "accent": "#38BDF8",
        "vora": "#BAE6FD",
        "fons_suau": "#F0F9FF",
    },
    "Índigo Espacial": {
        "primari": "#4F46E5",
        "secundari": "#312E81",
        "fons_fosc": "#0F1026",
        "accent": "#818CF8",
        "vora": "#C7D2FE",
        "fons_suau": "#EEF2FF",
    },
    "Maragda Digital": {
        "primari": "#0D9488",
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
    paleta = obtener_paleta_activa()
    primari = paleta["primari"]
    secundari = paleta["secundari"]
    fons_fosc = paleta["fons_fosc"]
    accent = paleta["accent"]
    vora = paleta["vora"]
    fons_suau = paleta["fons_suau"]

    css = html_limpio(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        :root {{
            --raia-primary: {primari};
            --raia-secondary: {secundari};
            --raia-dark: {fons_fosc};
            --raia-accent: {accent};
            --raia-border: {vora};
            --raia-soft: {fons_suau};
        }}

        html, body, [class*="css"], .stApp {{
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }}

        code, pre, .stCodeBlock {{
            font-family: 'JetBrains Mono', monospace !important;
        }}

        .stApp {{
            background: radial-gradient(circle at 92% 0%, {fons_suau} 0%, transparent 42%),
                        radial-gradient(circle at 4% 12%, {fons_suau} 0%, transparent 38%),
                        #F8FAFC;
        }}

        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 3.5rem;
            max-width: 1280px;
        }}

        h1, h2, h3, h4 {{
            color: #0F172A;
            letter-spacing: -0.025em;
            font-weight: 700;
        }}

        /* Banner dinàmic amb animació suau */
        @keyframes bannerGradient {{
            0% {{ background-position: 0% 50%; }}
            50% {{ background-position: 100% 50%; }}
            100% {{ background-position: 0% 50%; }}
        }}

        .uni-banner {{
            position: relative;
            background: linear-gradient(130deg, {fons_fosc} 0%, {secundari} 50%, {primari} 100%);
            background-size: 200% 200%;
            animation: bannerGradient 14s ease infinite;
            border-radius: 16px;
            padding: 2.2rem 2.5rem;
            margin-bottom: 1.65rem;
            color: #FFFFFF;
            overflow: hidden;
            box-shadow: 0 16px 36px -10px rgba(15, 23, 42, 0.28);
            border: 1px solid rgba(255, 255, 255, 0.14);
        }}

        .uni-banner-glow {{
            position: absolute;
            top: -50%;
            right: -10%;
            width: 380px;
            height: 380px;
            background: radial-gradient(circle, {accent}33 0%, transparent 70%);
            pointer-events: none;
        }}

        .uni-banner-grid {{
            position: absolute;
            inset: 0;
            background-image:
                linear-gradient(to right, rgba(255,255,255,0.06) 1px, transparent 1px),
                linear-gradient(to bottom, rgba(255,255,255,0.06) 1px, transparent 1px);
            background-size: 28px 28px;
            mask-image: radial-gradient(ellipse at 78% 35%, black 15%, transparent 75%);
            pointer-events: none;
        }}

        .uni-banner-content {{
            position: relative;
            z-index: 2;
        }}

        .uni-kicker {{
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.11em;
            color: {accent};
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(8px);
            border: 1px solid rgba(255, 255, 255, 0.22);
            padding: 4px 13px;
            border-radius: 999px;
            margin-bottom: 0.8rem;
        }}

        .uni-banner h1 {{
            font-size: 2.15rem !important;
            color: #FFFFFF !important;
            margin: 0 0 0.6rem 0 !important;
            line-height: 1.2;
            font-weight: 800 !important;
        }}

        .uni-banner p {{
            color: rgba(241, 245, 249, 0.93);
            font-size: 1.01rem;
            line-height: 1.6;
            margin: 0;
            max-width: 920px;
        }}

        .uni-meta {{
            margin-top: 1.15rem;
            padding-top: 0.85rem;
            border-top: 1px solid rgba(255, 255, 255, 0.16);
            font-size: 0.83rem;
            color: {vora};
            font-weight: 600;
        }}

        /* Etiquetes tècniques */
        .upc-tag {{
            display: inline-block;
            background: #F1F5F9;
            color: #1E293B;
            border: 1px solid #CBD5E1;
            padding: 3px 11px;
            border-radius: 6px;
            font-size: 0.73rem;
            font-weight: 600;
            letter-spacing: 0.03em;
            margin-right: 6px;
            margin-bottom: 6px;
        }}

        .upc-tag-blue {{
            display: inline-block;
            background: {fons_suau};
            color: {primari};
            border: 1px solid {vora};
            padding: 3px 11px;
            border-radius: 6px;
            font-size: 0.73rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            margin-right: 6px;
            margin-bottom: 6px;
        }}

        .upc-tag-green {{
            display: inline-block;
            background: #DCFCE7;
            color: #15803D;
            border: 1px solid #86EFAC;
            padding: 3px 11px;
            border-radius: 6px;
            font-size: 0.73rem;
            font-weight: 700;
            margin-right: 6px;
            margin-bottom: 6px;
        }}

        .upc-tag-amber {{
            display: inline-block;
            background: #FEF3C7;
            color: #B45309;
            border: 1px solid #FDE68A;
            padding: 3px 11px;
            border-radius: 6px;
            font-size: 0.73rem;
            font-weight: 700;
            margin-right: 6px;
            margin-bottom: 6px;
        }}

        /* Avisos personalitzats (custom alerts) */
        .avis-card {{
            border-radius: 12px;
            padding: 1rem 1.25rem;
            margin: 0.75rem 0;
            border: 1px solid #E2E8F0;
            border-left-width: 5px;
            background: #FFFFFF;
            box-shadow: 0 4px 14px -4px rgba(15, 23, 42, 0.06);
        }}
        .avis-header {{
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 0.35rem;
            font-size: 0.95rem;
            color: #0F172A;
        }}
        .avis-badge {{
            font-size: 0.68rem;
            font-weight: 800;
            padding: 2px 8px;
            border-radius: 4px;
            letter-spacing: 0.06em;
        }}
        .avis-body {{
            font-size: 0.9rem;
            color: #334155;
            line-height: 1.55;
        }}
        .avis-exit {{ border-left-color: #10B981; background: #F0FDF4; }}
        .avis-exit .avis-badge {{ background: #DCFCE7; color: #047857; }}
        .avis-info {{ border-left-color: {primari}; background: {fons_suau}; }}
        .avis-info .avis-badge {{ background: #FFFFFF; color: {primari}; border: 1px solid {vora}; }}
        .avis-alerta {{ border-left-color: #F59E0B; background: #FFFBEB; }}
        .avis-alerta .avis-badge {{ background: #FEF3C7; color: #B45309; }}
        .avis-error {{ border-left-color: #EF4444; background: #FEF2F2; }}
        .avis-error .avis-badge {{ background: #FEE2E2; color: #B91C1C; }}

        /* Mètriques amb micro-interacció */
        [data-testid="stMetric"] {{
            background: #FFFFFF;
            border-radius: 14px;
            padding: 16px 20px;
            border: 1px solid #E2E8F0;
            border-top: 4px solid {primari};
            box-shadow: 0 4px 14px -4px rgba(15, 23, 42, 0.05);
            transition: transform 0.2s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.2s ease;
        }}
        [data-testid="stMetric"]:hover {{
            transform: translateY(-3px);
            box-shadow: 0 12px 24px -6px rgba(15, 23, 42, 0.12);
        }}

        /* Contenidors i targetes interactives */
        [data-testid="stVerticalBlockBorderWrapper"] {{
            border-radius: 14px !important;
            border-color: #E2E8F0 !important;
            background: #FFFFFF;
            box-shadow: 0 3px 10px -3px rgba(15, 23, 42, 0.04);
            transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
        }}
        [data-testid="stVerticalBlockBorderWrapper"]:hover {{
            border-color: {vora} !important;
            box-shadow: 0 10px 24px -8px rgba(15, 23, 42, 0.1);
        }}

        /* ---------- Botons: primaris, secundaris i descàrrega ---------- */
        .stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {{
            position: relative;
            overflow: hidden;
            border-radius: 12px !important;
            font-weight: 650 !important;
            letter-spacing: -0.01em !important;
            padding: 0.55rem 1.1rem !important;
            cursor: pointer;
            transition: transform 0.16s cubic-bezier(0.16, 1, 0.3, 1),
                        box-shadow 0.2s ease, background-color 0.2s ease,
                        border-color 0.2s ease, color 0.2s ease !important;
            will-change: transform;
        }}
        /* Brillantor que travessa el botó en passar-hi el ratolí */
        .stButton > button::after, .stDownloadButton > button::after,
        .stFormSubmitButton > button::after {{
            content: "";
            position: absolute;
            inset: 0;
            background: linear-gradient(115deg, transparent 30%, rgba(255,255,255,0.35) 50%, transparent 70%);
            transform: translateX(-120%);
            transition: transform 0.55s ease;
            pointer-events: none;
        }}
        .stButton > button:hover::after, .stDownloadButton > button:hover::after,
        .stFormSubmitButton > button:hover::after {{
            transform: translateX(120%);
        }}
        .stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 10px 22px -8px rgba(15, 23, 42, 0.28) !important;
        }}
        .stButton > button:active, .stDownloadButton > button:active, .stFormSubmitButton > button:active {{
            transform: translateY(0) scale(0.97);
            box-shadow: 0 3px 8px -3px rgba(15, 23, 42, 0.25) !important;
            transition-duration: 0.06s !important;
        }}
        .stButton > button:focus-visible, .stDownloadButton > button:focus-visible,
        .stFormSubmitButton > button:focus-visible {{
            outline: 3px solid {accent} !important;
            outline-offset: 2px;
        }}
        .stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {{
            background: linear-gradient(135deg, {secundari} 0%, {primari} 60%, {accent} 130%) !important;
            background-size: 160% 160% !important;
            border: none !important;
            color: #FFFFFF !important;
            box-shadow: 0 8px 20px -8px {primari}99 !important;
        }}
        .stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {{
            background-position: 90% 50% !important;
            box-shadow: 0 14px 28px -10px {primari}B3 !important;
        }}
        .stButton > button[kind="secondary"], .stDownloadButton > button,
        .stFormSubmitButton > button[kind="secondary"] {{
            background: #FFFFFF !important;
            border: 1.5px solid #E2E8F0 !important;
            color: #1E293B !important;
        }}
        .stButton > button[kind="secondary"]:hover, .stDownloadButton > button:hover,
        .stFormSubmitButton > button[kind="secondary"]:hover {{
            border-color: {primari} !important;
            color: {primari} !important;
            background: {fons_suau} !important;
        }}
        .stButton > button:disabled, .stDownloadButton > button:disabled {{
            opacity: 0.55;
            transform: none !important;
            box-shadow: none !important;
            cursor: not-allowed;
        }}

        /* ---------- Entrada de contingut ---------- */
        @keyframes raiaFadeUp {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        .uni-banner, .avis-card, [data-testid="stMetric"] {{
            animation: raiaFadeUp 0.45s cubic-bezier(0.16, 1, 0.3, 1) both;
        }}
        [data-testid="stVerticalBlockBorderWrapper"] {{
            animation: raiaFadeUp 0.4s cubic-bezier(0.16, 1, 0.3, 1) both;
        }}
        [data-testid="stVerticalBlockBorderWrapper"]:hover {{
            transform: translateY(-2px);
        }}

        /* ---------- Camps de formulari ---------- */
        .stTextInput input, .stTextArea textarea, .stNumberInput input,
        .stDateInput input, [data-baseweb="select"] > div {{
            border-radius: 12px !important;
            border: 1.5px solid #E2E8F0 !important;
            background: #FFFFFF !important;
            transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
        }}
        .stTextInput input:hover, .stTextArea textarea:hover,
        .stNumberInput input:hover, [data-baseweb="select"] > div:hover {{
            border-color: {vora} !important;
        }}
        .stTextInput input:focus, .stTextArea textarea:focus,
        .stNumberInput input:focus, .stDateInput input:focus {{
            border-color: {primari} !important;
            box-shadow: 0 0 0 4px {accent}33 !important;
            outline: none !important;
        }}
        [data-baseweb="select"] > div:focus-within {{
            border-color: {primari} !important;
            box-shadow: 0 0 0 4px {accent}33 !important;
        }}
        .stTextInput label, .stSelectbox label, .stRadio label,
        .stCheckbox label, .stSlider label, .stTextArea label {{
            font-weight: 600 !important;
            color: #334155 !important;
        }}

        /* Opcions tipus píndola (radio / segmented control) */
        [data-testid="stRadio"] [role="radiogroup"] label,
        [data-testid="stSegmentedControl"] button {{
            border-radius: 999px !important;
            transition: background-color 0.18s ease, color 0.18s ease,
                        border-color 0.18s ease, transform 0.15s ease !important;
        }}
        [data-testid="stRadio"] [role="radiogroup"] label:hover {{
            background: {fons_suau};
        }}
        [data-testid="stSegmentedControl"] button:hover {{
            transform: translateY(-1px);
        }}
        [data-testid="stSegmentedControl"] button[aria-checked="true"] {{
            background: linear-gradient(135deg, {secundari}, {primari}) !important;
            color: #FFFFFF !important;
            border-color: transparent !important;
        }}

        /* Interruptors i caselles */
        [data-testid="stToggle"] label span[data-baseweb="checkbox"] > div:first-child,
        [data-testid="stCheckbox"] label span[data-baseweb="checkbox"] > div:first-child {{
            transition: background-color 0.2s ease, border-color 0.2s ease !important;
        }}

        /* ---------- Pestanyes ---------- */
        [data-baseweb="tab-list"] {{
            gap: 6px;
            border-bottom: 2px solid #E2E8F0;
        }}
        [data-baseweb="tab"] {{
            border-radius: 10px 10px 0 0 !important;
            font-weight: 600 !important;
            color: #64748B !important;
            transition: color 0.18s ease, background-color 0.18s ease !important;
        }}
        [data-baseweb="tab"]:hover {{
            color: {primari} !important;
            background: {fons_suau} !important;
        }}
        [data-baseweb="tab"][aria-selected="true"] {{
            color: {primari} !important;
        }}
        [data-baseweb="tab-highlight"] {{
            background: linear-gradient(90deg, {primari}, {accent}) !important;
            height: 3px !important;
            border-radius: 3px;
        }}

        /* ---------- Desplegables (expanders) ---------- */
        [data-testid="stExpander"] {{
            border: 1.5px solid #E2E8F0 !important;
            border-radius: 14px !important;
            background: #FFFFFF;
            overflow: hidden;
            transition: border-color 0.18s ease, box-shadow 0.18s ease;
        }}
        [data-testid="stExpander"]:hover {{
            border-color: {vora} !important;
            box-shadow: 0 8px 20px -10px rgba(15, 23, 42, 0.14);
        }}
        [data-testid="stExpander"] summary {{
            font-weight: 650 !important;
            color: #1E293B;
            transition: background-color 0.18s ease, color 0.18s ease;
        }}
        [data-testid="stExpander"] summary:hover {{
            background: {fons_suau};
            color: {primari};
        }}

        /* ---------- Barra de progrés animada ---------- */
        [data-testid="stProgress"] > div > div > div {{
            background: linear-gradient(90deg, {secundari}, {primari}, {accent}) !important;
            background-size: 200% 100% !important;
            animation: bannerGradient 3.5s ease infinite;
            border-radius: 999px;
            transition: width 0.6s cubic-bezier(0.16, 1, 0.3, 1);
        }}
        [data-testid="stProgress"] > div > div {{
            background: #E2E8F0 !important;
            border-radius: 999px;
        }}

        /* Control lliscant */
        [data-testid="stSlider"] [role="slider"] {{
            background: {primari} !important;
            border: 3px solid #FFFFFF !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.3) !important;
            transition: transform 0.15s ease !important;
        }}
        [data-testid="stSlider"] [role="slider"]:hover {{
            transform: scale(1.2);
        }}

        /* ---------- Navegació superior i barra lateral ---------- */
        [data-testid="stHeader"] {{
            background: rgba(248, 250, 252, 0.82) !important;
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
        }}
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #FFFFFF 0%, {fons_suau} 100%) !important;
            border-right: 1px solid #E2E8F0;
        }}
        [data-testid="stSidebarNav"] a, [data-testid="stPageLink"] a {{
            border-radius: 10px !important;
            font-weight: 550;
            transition: background-color 0.18s ease, color 0.18s ease,
                        transform 0.15s ease !important;
        }}
        [data-testid="stSidebarNav"] a:hover, [data-testid="stPageLink"] a:hover {{
            background: {fons_suau} !important;
            color: {primari} !important;
            transform: translateX(3px);
        }}
        [data-testid="stSidebarNav"] a[aria-current="page"] {{
            background: linear-gradient(90deg, {fons_suau}, transparent) !important;
            color: {primari} !important;
            font-weight: 700;
            box-shadow: inset 3px 0 0 {primari};
        }}

        /* ---------- Taules, codi i xat ---------- */
        [data-testid="stDataFrame"], [data-testid="stTable"] {{
            border-radius: 14px !important;
            overflow: hidden;
            border: 1px solid #E2E8F0;
            box-shadow: 0 4px 14px -6px rgba(15, 23, 42, 0.08);
        }}
        .stCodeBlock {{
            border-radius: 14px !important;
            border: 1px solid #1E293B;
            box-shadow: 0 10px 24px -12px rgba(15, 23, 42, 0.45);
        }}
        [data-testid="stChatMessage"] {{
            border-radius: 16px !important;
            border: 1px solid #E2E8F0;
            background: #FFFFFF;
            box-shadow: 0 3px 10px -4px rgba(15, 23, 42, 0.06);
            animation: raiaFadeUp 0.35s ease both;
        }}
        [data-testid="stChatInput"] {{
            border-radius: 16px !important;
            border: 1.5px solid #E2E8F0 !important;
            box-shadow: 0 8px 24px -12px rgba(15, 23, 42, 0.18);
            transition: border-color 0.18s ease, box-shadow 0.18s ease;
        }}
        [data-testid="stChatInput"]:focus-within {{
            border-color: {primari} !important;
            box-shadow: 0 0 0 4px {accent}33, 0 8px 24px -12px rgba(15, 23, 42, 0.18) !important;
        }}

        /* Alertes natives i avisos emergents */
        [data-testid="stAlert"] {{
            border-radius: 14px !important;
            border: 1px solid #E2E8F0;
            animation: raiaFadeUp 0.35s ease both;
        }}
        [data-testid="stToast"] {{
            border-radius: 14px !important;
            box-shadow: 0 16px 36px -12px rgba(15, 23, 42, 0.35) !important;
            border-left: 4px solid {primari};
        }}

        /* Etiquetes amb una mica de vida */
        .upc-tag, .upc-tag-blue, .upc-tag-green, .upc-tag-amber {{
            border-radius: 999px;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        .upc-tag:hover, .upc-tag-blue:hover, .upc-tag-green:hover, .upc-tag-amber:hover {{
            transform: translateY(-1px);
            box-shadow: 0 4px 10px -4px rgba(15, 23, 42, 0.2);
        }}

        /* Enllaços */
        .stMarkdown a {{
            color: {primari};
            font-weight: 600;
            text-decoration: none;
            background-image: linear-gradient(currentColor, currentColor);
            background-size: 0% 2px;
            background-repeat: no-repeat;
            background-position: 0 100%;
            transition: background-size 0.25s ease;
        }}
        .stMarkdown a:hover {{
            background-size: 100% 2px;
        }}

        /* Barra de desplaçament discreta */
        ::-webkit-scrollbar {{ width: 10px; height: 10px; }}
        ::-webkit-scrollbar-track {{ background: transparent; }}
        ::-webkit-scrollbar-thumb {{
            background: #CBD5E1;
            border-radius: 999px;
            border: 2px solid #F8FAFC;
        }}
        ::-webkit-scrollbar-thumb:hover {{ background: {primari}; }}

        /* Selecció de text amb el color del tema */
        ::selection {{ background: {accent}55; }}

        /* Pantalles petites */
        @media (max-width: 640px) {{
            .uni-banner {{ padding: 1.5rem 1.25rem; border-radius: 14px; }}
            .uni-banner h1 {{ font-size: 1.55rem !important; }}
            .block-container {{ padding-left: 1rem; padding-right: 1rem; }}
        }}

        /* Respecta qui prefereix menys moviment */
        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
            }}
        }}
        </style>
        """
    )
    st.markdown(css, unsafe_allow_html=True)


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
