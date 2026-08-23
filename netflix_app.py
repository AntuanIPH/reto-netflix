import streamlit as st
import pandas as pd
from google.cloud import firestore
from google.cloud.firestore_v1.base_query import FieldFilter
from google.oauth2 import service_account
from sqlalchemy import text


# Conexiones

firebase_creds = dict(st.secrets["firebase"])
credentials = service_account.Credentials.from_service_account_info(firebase_creds)
db = firestore.Client(credentials=credentials, project=firebase_creds["project_id"])
movies_col = db.collection("movies")

pg_conn = st.connection("postgresql", type="sql")



# Carga de películas desde Firestore (cacheada)

@st.cache_data
def load_movies():
    docs = list(movies_col.stream())
    rows = [d.to_dict() for d in docs]
    return pd.DataFrame(rows)


st.title("Netflix app")
movies_df = load_movies()
st.caption("Done! (using st.cache_data)")



# Sidebar: Mostrar todos los filmes

mostrar_todos = st.sidebar.checkbox("Mostrar todos los filmes")
if mostrar_todos:
    st.header("Todos los filmes")
    st.dataframe(movies_df)



# Sidebar: Buscar filmes por título (contiene, sin distinguir mayúsculas)

titulo_busqueda = st.sidebar.text_input("Título del filme:")
buscar = st.sidebar.button("Buscar filmes")
if buscar:
    resultado = movies_df[
        movies_df["name"].str.contains(titulo_busqueda, case=False, na=False)
    ]
    st.write(f"Total filmes mostrados: {len(resultado)}")
    st.dataframe(resultado)



# Sidebar: Filtrar por director

directores = sorted(movies_df["director"].dropna().unique()) if not movies_df.empty else []
director_seleccionado = st.sidebar.selectbox("Seleccionar Director", directores)
filtrar_director = st.sidebar.button("Filtrar director")
if filtrar_director:
    resultado_dir = movies_df[movies_df["director"] == director_seleccionado]
    st.write(f"Total filmes: {len(resultado_dir)}")
    st.dataframe(resultado_dir)



# Sidebar: Nuevo filme (insertar en Firestore)

st.sidebar.subheader("Nuevo filme")
nuevo_name = st.sidebar.text_input("Name:", key="nuevo_name")

companies = sorted(movies_df["company"].dropna().unique()) if not movies_df.empty else []
nuevo_company = st.sidebar.selectbox("Company", companies, key="nuevo_company")

nuevo_director = st.sidebar.selectbox("Director", directores, key="nuevo_director")

genres = sorted(movies_df["genre"].dropna().unique()) if not movies_df.empty else []
nuevo_genre = st.sidebar.selectbox("Genre", genres, key="nuevo_genre")

crear_filme = st.sidebar.button("Crear nuevo filme")
if crear_filme and nuevo_name:
    movies_col.add({
        "name": nuevo_name,
        "genre": nuevo_genre,
        "director": nuevo_director,
        "company": nuevo_company,
    })
    st.cache_data.clear()
    st.sidebar.success(f"Filme '{nuevo_name}' insertado correctamente")



# Sidebar: Libro de visitas (insertar en PostgreSQL)

st.sidebar.subheader("Libro de visitas")
visita_email = st.sidebar.text_input("email:", key="visita_email")
visita_comentario = st.sidebar.text_area("Comentario:", key="visita_comentario")
registrar_visita = st.sidebar.button("Registrar Visita")

if registrar_visita and visita_email and visita_comentario:
    with pg_conn.session as session:
        session.execute(
            text("INSERT INTO people (email, comment) VALUES (:email, :comment)"),
            {"email": visita_email, "comment": visita_comentario},
        )
        session.commit()
    st.sidebar.success("Visita registrada correctamente")



# Sidebar: Ver visitas

st.sidebar.subheader("Ver visitas")
ver_visitas = st.sidebar.button("Ver visitas")
if ver_visitas:
    visitas_df = pg_conn.query("SELECT email, comment FROM people;", ttl=0)
    for i, row in enumerate(visitas_df.itertuples(), start=1):
        st.sidebar.markdown(f"{i}. {row.comment} | {row.email}")