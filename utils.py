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
    "apuntes": ("Apuntes", ":material/menu_book:"),
    "ejercicios": ("Ejercicios", ":material/assignment:"),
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
    "ti", "tus", "ellas", "nosotras", "vosotros", "vosotras", "os", "mio", "mia",
    "mios", "mias", "tuyo", "tuya", "tuyos", "tuyas", "suyo", "suya", "suyos", "suyas",
    "nuestro", "nuestra", "nuestros", "nuestras", "vuestro", "vuestra", "vuestros", "vuestras",
    "esos", "esas", "estoy", "estas", "estamos", "estais", "estan", "este", "estes",
    "estemos", "esteis", "esten", "estare", "estaras", "estara", "estaremos", "estareis",
    "estaran", "estaria", "estarias", "estariamos", "estariais", "estarian", "estaba",
    "estabas", "estabamos", "estabais", "estaban", "estuve", "estuviste", "estuvo",
    "estuvimos", "estuvisteis", "estuvieron", "era", "eras", "eramos", "erais", "eran",
    "fui", "fuiste", "fue", "fuimos", "fuisteis", "fueron", "ser", "es", "son", "sea",
    "sean", "sido", "tiene", "tienen", "tener", "puede", "pueden", "cada", "asi",
    "amb", "els", "les", "per", "una", "del", "dels", "com", "mes", "seu",
    "seva", "son", "esta", "aquest", "aquesta", "aquests", "aquestes", "quin", "quina",
    "quins", "quines", "quan", "on", "perque", "doncs", "pero", "tambe", "nomes",
    "the", "and", "for", "that", "with", "this", "from", "are", "was", "were", "have", "has",
    "hola", "explica", "explicame", "dime", "que", "cual", "como", "funciona", "serveix",
    "hacer", "hace", "puedo", "puede", "sobre", "entre", "diferencia",
}


def normalizar(texto):
    """Elimina tildes y pasa a minúsculas para comparaciones robustas."""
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
    """Indexa todas las páginas de todos los PDFs de apuntes y ejercicios."""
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
    """Extrae términos clave limpios de la pregunta del usuario."""
    q_norm = normalizar(pregunta)
    tokens = re.findall(r"[a-z0-9_.\-]{2,}", q_norm)
    terminos = [t for t in tokens if t not in STOPWORDS and len(t) >= 2]
    return terminos


def buscar_contexto_relevante(pregunta, top_k=4):
    """
    Busca en los documentos subidos en la web.
    Devuelve una lista de fragmentos relevantes ordenados por puntuación.
    Si la pregunta no tiene relación real con el contenido de los PDFs, devuelve [].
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
            # Búsqueda por palabra o prefijo técnico
            patron = rf"\b{re.escape(tok)}"
            apariciones = len(re.findall(patron, txt_norm))
            if apariciones > 0:
                coincidencias_distintas += 1
                peso_termino = 3.5 if len(tok) >= 5 else 2.0
                score += peso_termino + min(apariciones, 6) * 0.6
            if tok in tit_norm:
                score += 2.5

        # Exigimos que al menos coincida un término clave real en el texto de la página
        if coincidencias_distintas == 0:
            continue

        # Si la pregunta tiene varios términos, premiar páginas que reúnan varios de ellos
        ratio_cobertura = coincidencias_distintas / len(terminos)
        score = score * (0.5 + 0.5 * ratio_cobertura)

        # Umbral mínimo de calidad para evitar falsos positivos
        if score >= 3.2 and (ratio_cobertura >= 0.34 or coincidencias_distintas >= 2):
            puntuados.append((score, f))

    puntuados.sort(key=lambda x: x[0], reverse=True)
    return [item[1] for item in puntuados[:top_k]]


def buscar_en_internet(pregunta):
    """
    Realiza una consulta gratuita en Internet (APIs abiertas de Wikipedia ES/CA/EN y DuckDuckGo)
    sin necesidad de API Key cuando la información no está en los documentos de la asignatura.
    """
    terminos = extraer_terminos_consulta(pregunta)
    consulta_limpia = " ".join(terminos) if terminos else pregunta.strip()
    resultados = []

    # 1. DuckDuckGo Instant Answer API (gratuita, sin clave)
    for q_try in [consulta_limpia, pregunta.strip()]:
        if not q_try:
            continue
        try:
            url_ddg = (
                "https://api.duckduckgo.com/?q="
                + urllib.parse.quote(q_try)
                + "&format=json&no_html=1&skip_disambig=1"
            )
            req = urllib.request.Request(url_ddg, headers={"User-Agent": "UPC-RAIA-AcademicPortal/2.0"})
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

    # 2. Wikipedia Open Search + Extracts API (Català, Español, English)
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
            req = urllib.request.Request(url_wiki, headers={"User-Agent": "UPC-RAIA-AcademicPortal/2.0"})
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
                            "titulo": f"{tit} (Wikipedia {lang.upper()})",
                            "fuente": f"Wikipedia ({lang.upper()})",
                            "url": url_art,
                            "extracto": ext[:900],
                        })
        except Exception:
            pass

    return resultados


def consultar_ia_gratis(proveedor, api_key, modelo, mensajes):
    """Conecta opcionalmente con Groq, Ollama local, HuggingFace o Gemini."""
    if proveedor == "Ollama Local (http://localhost:11434)":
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
            "max_tokens": 1024,
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "UPC-RAIA-Portal/2.0",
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
    """Renderiza una cabecera académica sobria estilo Universitat Politècnica (UPC) sin imágenes viejas ni emojis."""
    meta_html = f'<div class="upc-meta">{meta}</div>' if meta else ""
    st.markdown(
        f"""
        <div class="upc-header">
            <div class="upc-kicker">{kicker}</div>
            <h1>{titulo}</h1>
            <p>{subtitulo}</p>
            {meta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def inyectar_css():
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #F8FAFC;
        }
        .block-container {
            padding-top: 1.6rem;
            padding-bottom: 3rem;
            max-width: 1240px;
        }
        h1, h2, h3, h4 {
            color: #0F172A;
            letter-spacing: -0.3px;
            font-weight: 700;
        }
        /* Cabecera institucional estilo UPC / MIT OpenCourseWare */
        .upc-header {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 4px solid #005A9C;
            border-radius: 8px;
            padding: 1.75rem 2rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }
        .upc-kicker {
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #005A9C;
            margin-bottom: 0.35rem;
        }
        .upc-header h1 {
            font-size: 1.85rem !important;
            color: #0F172A !important;
            margin: 0 0 0.5rem 0 !important;
            line-height: 1.25;
        }
        .upc-header p {
            color: #475569;
            font-size: 0.98rem;
            line-height: 1.55;
            margin: 0;
            max-width: 920px;
        }
        .upc-meta {
            margin-top: 0.9rem;
            padding-top: 0.75rem;
            border-top: 1px solid #F1F5F9;
            font-size: 0.82rem;
            color: #64748B;
            font-weight: 500;
        }
        /* Etiquetas técnicas sobrias */
        .upc-tag {
            display: inline-block;
            background: #F1F5F9;
            color: #0F172A;
            border: 1px solid #CBD5E1;
            padding: 2px 10px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
            margin-right: 6px;
        }
        .upc-tag-blue {
            display: inline-block;
            background: #E0F2FE;
            color: #0369A1;
            border: 1px solid #BAE6FD;
            padding: 2px 10px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
            margin-right: 6px;
        }
        .upc-tag-amber {
            display: inline-block;
            background: #FEF3C7;
            color: #B45309;
            border: 1px solid #FDE68A;
            padding: 2px 10px;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
            margin-right: 6px;
        }
        /* Métricas académicas limpias */
        [data-testid="stMetric"] {
            background: #FFFFFF;
            border-radius: 8px;
            padding: 14px 18px;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #005A9C;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
        }
        /* Contenedores con borde limpio */
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 8px !important;
            border-color: #E2E8F0 !important;
            background: #FFFFFF;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.02);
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
        estado_txt = "[COMPLETADO]" if esta_hecho else "[PENDIENTE]"
        meta = f"{r.tipo.upper()} · {r.kb:,.0f} KB"
        if getattr(r, "paginas", 0) > 0:
            meta += f" · {r.paginas} pág. · Lectura estimada: {r.minutos} min"
        a.markdown(f"**{r.titulo}** &nbsp; :gray[{estado_txt}]  \n:gray[{meta} · Fichero: `{r.fichero}`]")

        label_btn = "Marcar pendiente" if esta_hecho else "Marcar leído"
        if b.button(
            label_btn,
            key=f"chk_{r.ruta}",
            use_container_width=True,
            type="primary" if esta_hecho else "secondary",
        ):
            alternar_completado(r.ruta)
            st.rerun()

        c.download_button(
            "Descargar PDF",
            ruta.read_bytes(),
            file_name=r.fichero,
            key=f"d_{r.ruta}",
            use_container_width=True,
        )

        if r.tipo == "pdf":
            if st.toggle("Abrir visor de documento en pantalla", key=f"v_{r.ruta}"):
                mostrar_pdf(ruta)
        elif r.tipo in ("png", "jpg", "jpeg"):
            st.image(str(ruta))


def biblioteca(clave, descripcion):
    etiqueta, _ = SECCIONES[clave]
    cabecera_universitaria(
        kicker=f"REPOSITORIO DOCENTE · {etiqueta.upper()}",
        titulo=etiqueta,
        subtitulo=descripcion,
    )

    df = escanear()
    df = df[df.clave == clave]
    if df.empty:
        st.info(f"Todavía no hay ficheros en la carpeta `{clave}/`.")
        return

    completados = obtener_progreso()
    hechos_seccion = sum(1 for r in df.ruta if r in completados)
    progreso_pct = hechos_seccion / len(df) if len(df) > 0 else 0.0

    col_p1, col_p2 = st.columns([4.5, 1], vertical_alignment="center")
    col_p1.progress(
        progreso_pct,
        text=f"Progreso de lectura en {etiqueta}: {hechos_seccion} de {len(df)} documentos ({progreso_pct*100:.0f}%)",
    )
    if col_p2.button("Completar todos", key=f"all_{clave}", use_container_width=True):
        for r in df.ruta:
            completados.add(r)
        st.rerun()

    c1, c2, c3 = st.columns([3, 1.5, 1.5])
    q = c1.text_input("Filtrar por título o tecnología", key=f"q_{clave}", placeholder="Ej. FastAPI, Streamlit, Unity...")
    tema = c2.selectbox("Bloque", ["Todos"] + sorted(df.tema.unique(), key=nat), key=f"t_{clave}")
    estado = c3.selectbox("Estado", ["Todos", "Pendientes", "Completados"], key=f"e_{clave}")

    if q:
        df = df[df.titulo.str.contains(q, case=False, regex=False)]
    if tema != "Todos":
        df = df[df.tema == tema]
    if estado == "Pendientes":
        df = df[~df.ruta.isin(completados)]
    elif estado == "Completados":
        df = df[df.ruta.isin(completados)]

    st.caption(f"Mostrando {len(df)} documento(s) disponibles")
    for nombre, grupo in df.groupby("tema", sort=False):
        if len(df.tema.unique()) > 1:
            st.subheader(nombre)
        for r in grupo.itertuples():
            tarjeta(r)
