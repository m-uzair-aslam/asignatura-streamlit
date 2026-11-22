import streamlit as st

from config import ASIGNATURA, EVALUACION, TEMARIO
from utils import BASE, escanear

df = escanear()
portada = BASE / "assets" / "portada.png"
if portada.exists():
    st.image(str(portada))

st.title(ASIGNATURA["titulo"])
st.caption(f'{ASIGNATURA["curso"]} · {ASIGNATURA["profesor"]}')
st.write(ASIGNATURA["descripcion"])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Documentos", len(df))
c2.metric("Apuntes", int((df.clave == "apuntes").sum()))
c3.metric("Ejercicios", int((df.clave == "ejercicios").sum()))
c4.metric("Peso total", f"{df.kb.sum() / 1024:.1f} MB")

st.subheader("Qué encontrarás")
a, b, c = st.columns(3)
with a.container(border=True):
    st.markdown("#### Apuntes")
    st.write("Teoría por temas, con visor de PDF y descarga directa.")
    st.page_link("vistas/apuntes.py", label="Ir a apuntes", icon=":material/menu_book:")
with b.container(border=True):
    st.markdown("#### Ejercicios")
    st.write("Problemas para practicar y comprobar tus resultados.")
    st.page_link("vistas/ejercicios.py", label="Ir a ejercicios", icon=":material/edit_note:")
with c.container(border=True):
    st.markdown("#### Buscador")
    st.write("Busca una palabra dentro del texto de todos los PDF.")
    st.page_link("vistas/buscar.py", label="Abrir buscador", icon=":material/search:")

izq, der = st.columns(2)
with izq:
    st.subheader("Objetivos")
    for o in ASIGNATURA["objetivos"]:
        st.markdown(f"- {o}")
    st.subheader("Temario")
    st.table({"Tema": [t for t, _ in TEMARIO], "Contenido": [d for _, d in TEMARIO]})
with der:
    st.subheader("Evaluación")
    st.bar_chart(EVALUACION, horizontal=True)
    st.caption("Peso de cada parte en la nota final (%).")