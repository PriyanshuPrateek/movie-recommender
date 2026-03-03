import streamlit as st
import pickle
import pandas as pd
import requests
import os
import gdown
from dotenv import load_dotenv

# LOAD ENV VARIABLES (For Local Development)

load_dotenv()
api_key = os.getenv("API_KEY")

# If deploying on Streamlit Cloud, use this instead:
# api_key = st.secrets["API_KEY"]

@st.cache_resource
def load_similarity():
    file_id = "1ex4RN7Kduo9dg4MCS-qndehDwlxrI_26"   # Your Drive File ID
    url = f"https://drive.google.com/uc?id={file_id}"
    output = "similarity.pkl"

    if not os.path.exists(output):
        with st.spinner("Downloading similarity matrix... Please wait ⏳"):
            gdown.download(url, output, quiet=False)

    with open(output, "rb") as f:
        return pickle.load(f)


# LOAD MOVIES DATA

@st.cache_resource
def load_movies():
    with open("movies_dic.pkl", "rb") as f:
        movies_dict = pickle.load(f)
    return pd.DataFrame(movies_dict)

similarity = load_similarity()
movies = load_movies()


# FETCH POSTER FROM TMDB
@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):

    if not api_key:
        return "https://via.placeholder.com/300x450?text=No+API+Key"

    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}"
        params = {
            "api_key": api_key,
            "language": "en-US"
        }

        response = requests.get(url, params=params, timeout=35)
        response.raise_for_status()

        data = response.json()
        poster_path = data.get("poster_path")

        if poster_path:
            return f"https://image.tmdb.org/t/p/w500{poster_path}"
        else:
            return "https://via.placeholder.com/300x450?text=No+Image"

    except requests.exceptions.RequestException:
        return "https://via.placeholder.com/300x450?text=Error"

# RECOMMEND FUNCTION
def recommend(movie_name):
    movie_index = movies[movies['title'] == movie_name].index[0]
    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_titles = []
    recommended_posters = []

    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_titles.append(movies.iloc[i[0]].title)
        recommended_posters.append(fetch_poster(movie_id))

    return recommended_titles, recommended_posters

# STREAMLIT UI
st.title("🎬 Movie Recommender System")

selected_movie_name = st.selectbox(
    "Select the Movie Name",
    movies['title'].values
)

if st.button("Recommend"):
    names, posters = recommend(selected_movie_name)

    cols = st.columns(5)

    for idx, col in enumerate(cols):
        with col:
            st.text(names[idx])
            st.image(posters[idx])