import sys
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "src" / "utils"))

from tmdb import search_movies, get_poster_url

st.title("🎬 TMDB API Test")

query = st.text_input("Search a movie", "Master")

if st.button("Search"):
    results = search_movies(query)

    if results:
        for movie in results[:5]:
            st.subheader(movie.get("title", "Unknown"))

            poster = get_poster_url(movie.get("poster_path"))

            if poster:
                st.image(poster, width=150)
            else:
                st.write("Poster not available")
    else:
        st.warning("No results found. Check API connection.")