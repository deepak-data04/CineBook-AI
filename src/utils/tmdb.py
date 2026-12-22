
import os
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv

# Load .env from the main project folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

TMDB_API_KEY = os.getenv("TMDB_API_KEY")

BASE_URL = "https://api.themoviedb.org/3"
IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"


@st.cache_data(ttl=86400)
def search_movies(query, year=None):
    """Search movies using TMDB API."""

    if not TMDB_API_KEY:
        return []

    url = f"{BASE_URL}/search/movie"

    params = {
        "api_key": TMDB_API_KEY,
        "query": query,
        "language": "en-US",
        "include_adult": False
    }

    if year:
        params["year"] = int(year)

    try:
        response = requests.get(
            url,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        return response.json().get("results", [])

    except requests.RequestException:
        return []


def get_poster_url(poster_path):
    """Convert TMDB poster path into a complete image URL."""

    if not poster_path:
        return None

    return f"{IMAGE_BASE_URL}{poster_path}"


def find_movie_poster(title: str, year=None):
    """Find a movie poster using TMDB."""
    results = search_movies(title, year)

    if not results:
        return None

    clean_title = title.strip().lower()

    # First priority: exact title match
    for movie in results:
        tmdb_title = movie.get("title", "").strip().lower()
        original_title = movie.get("original_title", "").strip().lower()

        release_date = movie.get("release_date", "")
        tmdb_year = release_date[:4] if release_date else ""

        if (
            clean_title in (tmdb_title, original_title)
            and tmdb_year == str(year)
        ):
            return get_poster_url(movie.get("poster_path"))

    # Second priority: exact title match without year
    for movie in results:
        tmdb_title = movie.get("title", "").strip().lower()
        original_title = movie.get("original_title", "").strip().lower()

        if clean_title in (tmdb_title, original_title):
            return get_poster_url(movie.get("poster_path"))

    return None
