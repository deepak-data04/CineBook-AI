
import streamlit as st
import os
import requests
import html
import re
import unicodedata
from difflib import SequenceMatcher

from dotenv import load_dotenv
from src.database.movies_db import get_all_movies
from src.booking.theatre import get_all_theatres
from src.booking.shows_db import get_showtimes, get_show_id
from src.booking.seats import get_all_seats
from src.database.bookings_db import save_booking, get_all_bookings
from src.genai.recommendations import recommend_movies, search_movies
from src.genai.ai_movie_assistant import get_movie_assistant_response


load_dotenv()

# =====================================================
# CONFIGURATION
# =====================================================

TICKET_PRICE = 200
TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")

st.set_page_config(
    page_title="CineBook AI",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# PREMIUM CINEMA THEME
# =====================================================

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, #29152f 0%, transparent 35%),
        radial-gradient(ellipse at 90% 90%, #30101e 0%, transparent 35%),
        #090910;
    color: #ffffff;
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    color: #ffffff !important;
    font-weight: 800 !important;
}

p, label {
    color: #d4cddd;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #191321, #0e0c16);
    border-right: 1px solid #38263f;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2 {
    color: white !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 10px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: #211b2b;
    border: 1px solid #382c46;
    border-radius: 12px;
    padding: 10px 14px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #38213e;
    border-color: #e14b72;
}

/* BUTTONS */

.stButton > button {
    border-radius: 10px;
    font-weight: 700;
    border: 1px solid #56344f;
    transition: 0.2s ease;
}

.stButton > button:hover {
    border-color: #ff527c;
    color: white;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(100deg, #a72854, #e34769);
    color: white;
    border: none;
}

/* INPUTS */

div[data-baseweb="select"] > div {
    background-color: #1c1927;
    border: 1px solid #49354e;
    border-radius: 10px;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #241b31, #15121e);
    border: 1px solid #49344f;
    border-radius: 16px;
    padding: 22px;
}

div[data-testid="stMetricLabel"] {
    color: #c8b9d1;
}

div[data-testid="stMetricValue"] {
    color: #ffffff;
    font-weight: 800;
}

/* HERO */

.hero-section {
    padding: 65px 45px;
    border-radius: 24px;
    background: linear-gradient(115deg, #100d1c, #32142f, #761e40);
    border: 1px solid #70415f;
    box-shadow: 0 15px 45px rgba(0,0,0,0.4);
    margin-bottom: 35px;
}

.hero-tag {
    color: #ff91ac;
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 4px;
    margin-bottom: 18px;
}

.hero-title {
    color: #ffffff;
    font-size: 52px;
    font-weight: 900;
    line-height: 1.2;
    margin-bottom: 18px;
}

.hero-highlight {
    color: #ff7295;
}

.hero-description {
    color: #e0d5e4;
    font-size: 17px;
    line-height: 1.7;
    max-width: 650px;
}

/* SECTION LABEL */

.section-tag {
    color: #f27b9a;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 3px;
}

/* FEATURE CARDS */

.feature-card {
    background: linear-gradient(145deg, #241b31, #15121e);
    border: 1px solid #49344f;
    border-radius: 17px;
    padding: 23px;
    min-height: 170px;
}

.feature-icon {
    font-size: 32px;
    margin-bottom: 12px;
}

.feature-title {
    color: white;
    font-size: 18px;
    font-weight: 750;
    margin-bottom: 7px;
}

.feature-description {
    color: #bdb2c6;
    font-size: 14px;
    line-height: 1.5;
}

/* POSTER CARDS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(160deg, #211b2b, #12111a);
    border: 1px solid #3d3047;
    border-radius: 15px;
    padding: 8px;
    overflow: hidden;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: #e34c78;
}

div[data-testid="stImage"] img {
    border-radius: 10px;
}

/* MOVIE TITLE */

.movie-title {
    color: #ffffff;
    text-align: center;
    font-size: 13px;
    font-weight: 750;
    line-height: 1.4;
    padding: 10px 3px 2px 3px;
    min-height: 38px;
    overflow-wrap: anywhere;
}

.movie-year {
    color: #d18aa9;
    text-align: center;
    font-size: 11px;
    font-weight: 500;
    padding-bottom: 7px;
}

/* MISSING POSTER */

.poster-placeholder {
    height: 320px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    background: linear-gradient(145deg, #21172e, #451d38);
    border: 1px solid #68405e;
    border-radius: 12px;
    color: #e9a0bb;
    font-size: 17px;
    font-weight: 700;
}

hr {
    border-color: #3a2b43;
}

.footer {
    text-align: center;
    padding: 30px 10px;
    color: #958a9f;
    border-top: 1px solid #34253f;
    margin-top: 35px;
}

@media (max-width: 768px) {
    .hero-section {
        padding: 35px 22px;
    }

    .hero-title {
        font-size: 34px;
    }
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# DATA FUNCTIONS
# =====================================================

def load_movies():
    return get_all_movies()


def load_theatres():
    return get_all_theatres()


# =====================================================
# IMPROVED TMDB POSTER MATCHING
# =====================================================

def normalize_movie_title(title):
    """Normalize title for better matching."""

    title = unicodedata.normalize("NFKC", str(title or ""))
    title = title.casefold().strip()

    title = re.sub(r"\([^)]*\)", " ", title)
    title = re.sub(r"\[[^\]]*\]", " ", title)
    title = re.sub(r"[^\w\s]", " ", title)
    title = re.sub(r"\s+", " ", title)

    return title.strip()


def title_similarity(title1, title2):
    """Compare two movie titles."""

    a = normalize_movie_title(title1)
    b = normalize_movie_title(title2)

    if not a or not b:
        return 0

    if a == b:
        return 1.0

    direct_score = SequenceMatcher(None, a, b).ratio()

    words_a = set(a.split())
    words_b = set(b.split())

    if words_a and words_b:
        overlap = len(words_a & words_b) / max(
            len(words_a),
            len(words_b)
        )
    else:
        overlap = 0

    return max(direct_score, overlap)


@st.cache_data(show_spinner=False, ttl=86400)
def get_movie_poster(title, year=None):
    """
    Search TMDB using multiple title attempts.
    Prefer matching titles and release years.
    Avoid unrelated posters.
    """

    if not TMDB_API_KEY or not title:
        return None

    title = str(title).strip()

    try:
        release_year = int(year) if year else None
    except (TypeError, ValueError):
        release_year = None

    # Different search attempts
    search_queries = []

    search_queries.append(title)

    # Remove special characters
    clean_title = re.sub(r"[^\w\s]", " ", title)
    clean_title = re.sub(r"\s+", " ", clean_title).strip()

    if clean_title and clean_title.casefold() != title.casefold():
        search_queries.append(clean_title)

    # Remove repeated queries
    search_queries = list(dict.fromkeys(search_queries))

    best_poster = None
    best_score = 0

    for search_query in search_queries:

        params = {
            "api_key": TMDB_API_KEY,
            "query": search_query,
            "include_adult": False,
            "language": "en-US",
            "page": 1
        }

        if release_year:
            params["year"] = release_year

        try:
            response = requests.get(
                "https://api.themoviedb.org/3/search/movie",
                params=params,
                timeout=15
            )

            response.raise_for_status()

            results = response.json().get("results", [])

        except (requests.RequestException, ValueError):
            continue

        for movie in results:

            poster_path = movie.get("poster_path")

            if not poster_path:
                continue

            tmdb_title = movie.get("title", "")
            original_title = movie.get("original_title", "")

            # Compare both TMDB title fields
            similarity = max(
                title_similarity(title, tmdb_title),
                title_similarity(title, original_title)
            )

            tmdb_year = None
            release_date = movie.get("release_date", "")

            if release_date and len(release_date) >= 4:
                try:
                    tmdb_year = int(release_date[:4])
                except (TypeError, ValueError):
                    tmdb_year = None

            # Calculate year match score
            if release_year and tmdb_year:

                year_difference = abs(release_year - tmdb_year)

                if year_difference == 0:
                    year_score = 1.0
                elif year_difference == 1:
                    year_score = 0.80
                elif year_difference == 2:
                    year_score = 0.60
                else:
                    year_score = 0.0

            elif not release_year:
                year_score = 0.70

            else:
                year_score = 0.40

            # Title match is more important than year
            final_score = (similarity * 0.80) + (year_score * 0.20)

            # Reject weak title matches
            if similarity < 0.72:
                continue

            # Reject results with very different release years
            if release_year and tmdb_year:
                if abs(release_year - tmdb_year) > 2:
                    continue

            if final_score > best_score:
                best_score = final_score
                best_poster = (
                    "https://image.tmdb.org/t/p/w500"
                    + poster_path
                )

    # Return only reasonably strong matches
    if best_score >= 0.70:
        return best_poster

    return None


# =====================================================
# POSTER DISPLAY HELPER
# =====================================================

def get_poster_for_movie(movie):
    """
    Use database poster first.
    If missing, search TMDB.
    """

    poster = (
        movie.get("poster_url")
        or movie.get("poster")
        or movie.get("image_url")
    )

    if poster:
        return poster

    title = movie.get("title", "")
    year = movie.get("release_year")

    return get_movie_poster(title, year)


# =====================================================
# SEAT SELECTION
# =====================================================

def toggle_seat(seat_number, selection_key):

    selected = set(
        st.session_state.get(selection_key, [])
    )

    if seat_number in selected:
        selected.remove(seat_number)
    else:
        selected.add(seat_number)

    st.session_state[selection_key] = sorted(selected)


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("""
    <div style="text-align:center;padding:22px 5px;">
        <div style="font-size:55px;">🎬</div>
        <h2 style="margin:5px 0;">CINEBOOK AI</h2>
        <div style="
            color:#d47a9b;
            font-size:11px;
            letter-spacing:3px;
            font-weight:800;
        ">
            YOUR CINEMA EXPERIENCE
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown(
        "<p style='color:#a99ab5;font-size:11px;"
        "letter-spacing:2px;font-weight:800;'>NAVIGATION</p>",
        unsafe_allow_html=True
    )

    menu = st.radio(
        "MAIN MENU",
        options=["Home", "Movies", "Book Tickets", "My Bookings", "AI Recommendations", "AI Movie Assistant", "Analytics"],
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown("""
    <div style="
        background:#211a2d;
        padding:16px;
        border-radius:13px;
        border:1px solid #44304f;
    ">
        <div style="font-size:23px;">🍿</div>
        <div style="color:white;font-weight:700;">
            Movie Time!
        </div>
        <div style="color:#aaa3b5;font-size:12px;">
            Your next favourite film is waiting.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.caption("CineBook AI • Movie Ticket Booking")


# =====================================================
# HOME PAGE
# =====================================================


if menu == "Home":

    st.markdown("""
    <style>
    .cinema-hero {
        background:
            radial-gradient(circle at 85% 20%, rgba(130, 40, 180, 0.35), transparent 35%),
            linear-gradient(120deg, #100d1c 0%, #21102e 55%, #3b1028 100%);
        padding: 65px 45px;
        border-radius: 22px;
        border: 1px solid rgba(255,255,255,0.12);
        margin-bottom: 35px;
        box-shadow: 0 15px 40px rgba(0,0,0,0.35);
    }

    .cinema-tag {
        color: #ff668c;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 4px;
        margin-bottom: 20px;
    }

    .cinema-title {
        color: white;
        font-size: 48px;
        font-weight: 900;
        line-height: 1.2;
        margin-bottom: 18px;
    }

    .cinema-highlight {
        color: #ff5277;
    }

    .cinema-description {
        color: #d2c9dc;
        font-size: 16px;
        line-height: 1.8;
        max-width: 650px;
    }

    .home-feature {
        background: linear-gradient(145deg, #211b30, #15121f);
        border: 1px solid rgba(255,255,255,0.10);
        border-radius: 18px;
        padding: 28px 22px;
        min-height: 185px;
        box-shadow: 0 8px 25px rgba(0,0,0,0.2);
    }

    .home-feature-icon {
        font-size: 32px;
        margin-bottom: 18px;
    }

    .home-feature-title {
        color: white;
        font-size: 19px;
        font-weight: 800;
        margin-bottom: 12px;
    }

    .home-feature-text {
        color: #bdb4ca;
        font-size: 13px;
        line-height: 1.7;
    }

    .home-footer {
        text-align: center;
        padding: 35px 15px;
        margin-top: 35px;
        border-top: 1px solid rgba(255,255,255,0.12);
    }

    @media (max-width: 768px) {
        .cinema-title {
            font-size: 32px;
        }
        .cinema-hero {
            padding: 35px 22px;
        }
    }
    </style>

    <div class="cinema-hero">
        <div class="cinema-tag">WELCOME TO CINEBOOK AI</div>
        <div class="cinema-title">
            Experience Movies.<br>
            <span class="cinema-highlight">Book Your Moment.</span>
        </div>
        <div class="cinema-description">
            Your movie experience starts here.
            Discover your favourite movies, explore theatres,
            choose your perfect seats and enjoy unforgettable
            moments on the big screen.
        </div>
    </div>
    """, unsafe_allow_html=True)

    movies = load_movies()
    theatres = load_theatres()

    st.markdown(
        '<div class="section-tag">✦ CINEMA OVERVIEW</div>',
        unsafe_allow_html=True
    )

    st.subheader("Your Cinema at a Glance")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("🎬 Total Movies", len(movies))

    with col2:
        st.metric("🏢 Total Theatres", len(theatres))

    with col3:
        st.metric("🎟️ Ticket Price", f"₹{TICKET_PRICE}")

    st.markdown("---")

    st.markdown(
        '<div class="section-tag">✦ YOUR EXPERIENCE</div>',
        unsafe_allow_html=True
    )

    st.subheader("Your Movie Journey")

    c1, c2, c3 = st.columns(3, gap="medium")

    with c1:
        st.markdown("""
        <div class="home-feature">
            <div class="home-feature-icon">🎬</div>
            <div class="home-feature-title">Explore Movies</div>
            <div class="home-feature-text">
                Discover your favourite movies and explore
                the movie collection with posters and details.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="home-feature">
            <div class="home-feature-icon">💺</div>
            <div class="home-feature-title">Choose Your Seats</div>
            <div class="home-feature-text">
                Select your preferred theatre, showtime
                and available seats with ease.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="home-feature">
            <div class="home-feature-icon">🍿</div>
            <div class="home-feature-title">Enjoy the Show</div>
            <div class="home-feature-text">
                Confirm your tickets and get ready
                for an unforgettable cinema experience.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="home-footer">
        <div style="font-size:35px;">🎬</div>
        <div style="color:white;font-size:20px;font-weight:900;
                    letter-spacing:3px;margin-top:10px;">
            LIGHTS. CAMERA. CINEBOOK!
        </div>
        <div style="color:#aaa;margin-top:10px;font-size:13px;">
            Made for movie lovers. Powered by technology.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("🤖 AI Movie Recommendations")
    st.write("Discover movies based on your preferences.")

    genres = sorted({
        str(movie.get("genre", "")).strip()
        for movie in movies
        if movie.get("genre")
    })

    languages = sorted({
        str(movie.get("language", "")).strip()
        for movie in movies
        if movie.get("language")
    })

    col1, col2 = st.columns(2)

    with col1:
        selected_genre = st.selectbox(
            "Choose Genre",
            ["All"] + genres
        )

    with col2:
        selected_language = st.selectbox(
            "Choose Language",
            ["All"] + languages
        )

    if st.button("✨ Recommend Movies"):
        recommendations = recommend_movies(
            movies,
            genre=selected_genre,
            language=selected_language
        )

        if recommendations:
            st.success(
                f"{len(recommendations)} movies found!"
            )

            for movie in recommendations:
                st.write(
                    f"🎬 {movie.get('title', 'Unknown Movie')} "
                    f"({movie.get('release_year', 'N/A')})"
                )
        else:
            st.warning("No matching movies found.")



# =====================================================
# MOVIES PAGE
# =====================================================

elif menu == "Movies":

    st.markdown(
        '<div class="section-tag">MOVIE COLLECTION</div>',
        unsafe_allow_html=True
    )

    st.header("🎥 Explore Movies")

    st.caption(
        "Discover movies and browse your favourite movie posters."
    )

    movies = load_movies()

    if movies:

        years = sorted(
            {
                int(movie["release_year"])
                for movie in movies
                if movie.get("release_year") is not None
            },
            reverse=True
        )

        year_options = ["All Years"] + years

        selected_year = st.selectbox(
            "📅 Select Release Year",
            year_options
        )

        if selected_year == "All Years":

            filtered_movies = movies

        else:

            filtered_movies = [
                movie for movie in movies
                if movie.get("release_year") is not None
                and int(movie["release_year"]) == selected_year
            ]

        # Remove duplicate title/year entries from display only
        seen_movies = set()
        unique_movies = []

        for movie in filtered_movies:

            movie_key = (
                str(movie.get("title", "")).strip().casefold(),
                str(movie.get("release_year", "")).strip()
            )

            if movie_key not in seen_movies:
                seen_movies.add(movie_key)
                unique_movies.append(movie)

        filtered_movies = unique_movies

        st.markdown("---")

        st.caption(f"🎬 {len(filtered_movies)} movies found")

        if filtered_movies:

            for start in range(0, len(filtered_movies), 4):

                movie_columns = st.columns(4, gap="medium")

                for column, movie in zip(
                    movie_columns,
                    filtered_movies[start:start + 4]
                ):

                    with column:

                        title = movie.get(
                            "title",
                            "Unknown Movie"
                        )

                        year = movie.get("release_year")

                        safe_title = html.escape(str(title))

                        safe_year = html.escape(
                            str(year) if year else ""
                        )

                        # Improved poster matching
                        poster = get_poster_for_movie(movie)

                        with st.container(border=True):

                            if poster:

                                st.image(
                                    poster,
                                    use_container_width=True
                                )

                            else:

                                st.markdown("""
                                <div class="poster-placeholder">
                                    <div style="font-size:45px;">🎬</div>
                                    <div>Poster Coming Soon</div>
                                </div>
                                """, unsafe_allow_html=True)

                            st.markdown(
                                f"""
                                <div class="movie-title">
                                    {safe_title}
                                </div>
                                <div class="movie-year">
                                    {safe_year}
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

        else:
            st.info("No movies available for this year.")

    else:
        st.warning("No movies found.")


# =====================================================
# BOOK TICKETS PAGE
# =====================================================

elif menu == "Book Tickets":

    st.markdown(
        '<div class="section-tag">RESERVE YOUR SEATS</div>',
        unsafe_allow_html=True
    )

    st.header("🎟️ Book Your Tickets")

    st.caption(
        "Choose your movie, theatre, showtime and preferred seats."
    )

    movies = load_movies()
    theatres = load_theatres()

    if not movies:
        st.error("No movies available.")
        st.stop()

    if not theatres:
        st.error("No theatres available.")
        st.stop()

    movie_options = {
        movie["title"]: movie
        for movie in movies
    }

    selected_movie_title = st.selectbox(
        "🎬 Select Movie",
        list(movie_options.keys())
    )

    selected_movie = movie_options[selected_movie_title]
    movie_id = selected_movie["movie_id"]

    theatre_options = {
        theatre["theatre_name"]: theatre
        for theatre in theatres
    }

    selected_theatre_name = st.selectbox(
        "🏢 Select Theatre",
        list(theatre_options.keys())
    )

    showtimes = get_showtimes(selected_theatre_name)

    if not showtimes:
        st.warning("No showtimes available for this theatre.")
        st.stop()

    selected_showtime = st.selectbox(
        "🕒 Select Showtime",
        showtimes
    )

    show_id = get_show_id(
        selected_theatre_name,
        selected_showtime
    )

    if show_id is None:
        st.error("Show not found.")
        st.stop()

    st.markdown("---")

    st.subheader("💺 Select Your Seats")

    seats = get_all_seats(movie_id, show_id)

    available_seats = [
        seat["seat_number"]
        for seat in seats
        if seat["status"] == "Available"
    ]

    booked_seats = [
        seat["seat_number"]
        for seat in seats
        if seat["status"] != "Available"
    ]

    st.write(f"Total seats: {len(seats)}")

    selection_key = f"selected_{movie_id}_{show_id}"

    if selection_key not in st.session_state:
        st.session_state[selection_key] = []

    st.session_state[selection_key] = [
        seat
        for seat in st.session_state[selection_key]
        if seat in available_seats
    ]

    selected_seats = st.session_state[selection_key]

    legend1, legend2, legend3 = st.columns(3)

    with legend1:
        st.markdown("🟩 Available")

    with legend2:
        st.markdown("🟦 Selected")

    with legend3:
        st.markdown("🟥 Booked")

    st.markdown("---")
    st.markdown("### SCREEN")

    st.markdown("""
    <div style="
        background:linear-gradient(
            90deg,
            #6e304e,
            #f27b9a,
            #6e304e
        );
        height:6px;
        border-radius:50%;
        margin-bottom:20px;
        box-shadow:0 0 15px #a84370;
    "></div>
    """, unsafe_allow_html=True)

    for row_letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":

        seat_columns = st.columns(25, gap="small")

        for number, column in enumerate(
            seat_columns,
            start=1
        ):

            seat_number = f"{row_letter}{number}"

            with column:

                is_booked = seat_number in booked_seats
                is_selected = seat_number in selected_seats

                if is_booked:
                    button_label = "🟥"
                    button_type = "secondary"

                elif is_selected:
                    button_label = "🟦"
                    button_type = "primary"

                else:
                    button_label = "🟩"
                    button_type = "secondary"

                st.button(
                    button_label,
                    key=f"seat_{movie_id}_{show_id}_{seat_number}",
                    help=seat_number,
                    disabled=is_booked,
                    type=button_type,
                    use_container_width=True,
                    on_click=toggle_seat,
                    args=(seat_number, selection_key)
                )

                st.caption(seat_number)

    st.markdown("---")

    selected_seats = st.session_state[selection_key]

    ticket_count = len(selected_seats)
    total_amount = ticket_count * TICKET_PRICE

    st.write(
        f"**Selected Seats:** "
        f"{', '.join(selected_seats) if selected_seats else 'None'}"
    )

    st.write(f"**Selected Tickets:** {ticket_count}")
    st.write(f"**Ticket Price:** ₹{TICKET_PRICE}")

    st.subheader(f"Total Amount: ₹{total_amount}")

    if st.button("Confirm Booking", type="primary"):

        if not selected_seats:

            st.warning("Please select at least one seat.")

        else:

            booking_data = {
                "movie_id": movie_id,
                "show_id": show_id,
                "selected_seats": selected_seats,
                "total_tickets": ticket_count,
                "total_amount": total_amount,
                "theatre": selected_theatre_name,
                "showtime": selected_showtime
            }

            try:

                booking_id = save_booking(booking_data)

                st.session_state[selection_key] = []

                st.success(
                    f"Booking successful! Booking ID: {booking_id}"
                )

                st.balloons()


            except ValueError as error:

                st.warning(str(error))


            except Exception as error:

                st.error("Booking failed. Please try again.")


# =====================================================
# MY BOOKINGS PAGE
# =====================================================

elif menu == "My Bookings":

    st.markdown(
        '<div class="section-tag">YOUR BOOKING HISTORY</div>',
        unsafe_allow_html=True
    )

    st.header("📋 My Bookings")

    st.caption(
        "All your movie ticket bookings in one place."
    )

    try:

        bookings = get_all_bookings()

        if bookings:

            st.dataframe(
                bookings,
                use_container_width=True
            )

        else:
            st.info("No bookings found.")

    except Exception as error:
        st.error(f"Unable to load bookings: {error}")

# =====================================================
# ANALYTICS PAGE
# =====================================================

elif menu == "Analytics":

    st.header("📊 Analytics Dashboard")

    st.subheader("Total Bookings")

    try:
        bookings = get_all_bookings()

        total_bookings = len(bookings) if bookings else 0

        st.metric(
            label="Total Bookings",
            value=total_bookings
        )

        st.subheader("Total Revenue")

        total_revenue = sum(
            float(booking.get("total_amount", 0) or 0)
            for booking in bookings
        )

        st.metric(
            label="Total Revenue",
            value=f"₹{total_revenue:,.2f}"
        )

        st.markdown("---")

        st.subheader("🎬 Popular Movies")

        if bookings:

            movie_bookings = {}

            for booking in bookings:
                movie = booking.get("movie_name", "Unknown Movie")
                tickets = int(booking.get("total_tickets", 0) or 0)

                movie_bookings[movie] = (
                    movie_bookings.get(movie, 0) + tickets
                )

            popular_movies = sorted(
                movie_bookings.items(),
                key=lambda item: item[1],
                reverse=True
            )

            st.bar_chart(
                dict(popular_movies[:10])
            )

        else:
            st.info("No movie booking data available.")
        # =====================================================
        # THEATRE-WISE BOOKING ANALYTICS
        # =====================================================

        st.markdown("---")

        st.subheader("🏢 Theatre-wise Bookings")

        if bookings:

            theatre_bookings = {}

            for booking in bookings:

                theatre = booking.get(
                    "theatre",
                    "Unknown Theatre"
                )

                theatre_bookings[theatre] = (
                    theatre_bookings.get(theatre, 0) + 1
                )

            st.bar_chart(theatre_bookings)

        else:

            st.info("No theatre booking data available.")

        # =====================================================
        # BOOKING TRENDS
        # =====================================================

        st.markdown("---")
        st.subheader("📈 Booking Trends")

        if bookings:

            booking_trends = {}

            for booking in bookings:

                booking_time = booking.get("booking_time")

                if booking_time:

                    if hasattr(booking_time, "strftime"):
                        date_label = booking_time.strftime("%Y-%m-%d")
                    else:
                        date_label = str(booking_time)[:10]

                    booking_trends[date_label] = (
                        booking_trends.get(date_label, 0) + 1
                    )

            if booking_trends:

                sorted_trends = dict(sorted(booking_trends.items()))

                dates = list(sorted_trends.keys())
                counts = list(sorted_trends.values())

                st.line_chart({
                    "Date": dates,
                    "Bookings": counts
                }, x="Date", y="Bookings")

            else:
                st.info("No booking trend data available.")

        else:
            st.info("No bookings available.")



    except Exception as error:
        st.error(f"Unable to load booking analytics: {error}")


# =====================================================
# AI MOVIE RECOMMENDATIONS PAGE
# =====================================================

elif menu == "AI Recommendations":

    st.markdown(
        '<div class="section-tag">PERSONALIZED MOVIE PICKS</div>',
        unsafe_allow_html=True
    )

    st.header("🎯 AI Movie Recommendations")

    st.caption(
        "Discover movies based on your favourite genre, language and year."
    )

    try:
        movies = load_movies()

        if not movies:
            st.warning("No movies available.")
        else:

            genres = sorted({
                str(movie.get("genre")).strip()
                for movie in movies
                if movie.get("genre")
            })

            languages = sorted({
                str(movie.get("language")).strip()
                for movie in movies
                if movie.get("language")
            })

            years = sorted({
                str(movie.get("release_year")).strip()
                for movie in movies
                if movie.get("release_year")
            }, reverse=True)

            st.subheader("✨ Your Movie Preferences")

            col1, col2, col3 = st.columns(3)

            with col1:
                selected_genre = st.selectbox(
                    "🎭 Select Genre",
                    ["All"] + genres
                )

            with col2:
                selected_language = st.selectbox(
                    "🌐 Select Language",
                    ["All"] + languages
                )

            with col3:
                selected_year = st.selectbox(
                    "📅 Release Year",
                    ["All"] + years
                )

            if st.button(
                "✨ Get My Recommendations",
                type="primary",
                use_container_width=True
            ):

                recommendations = recommend_movies(
                    movies,
                    genre=selected_genre,
                    language=selected_language,
                    release_year=selected_year,
                    limit=10
                )

                st.session_state["movie_recommendations"] = recommendations

            recommendations = st.session_state.get(
                "movie_recommendations",
                []
            )

            if recommendations:

                st.markdown("---")

                st.subheader("🍿 Recommended For You")

                st.caption(
                    f"We found {len(recommendations)} movies matching your preferences."
                )

                for start in range(0, len(recommendations), 4):

                    columns = st.columns(4, gap="medium")

                    for column, movie in zip(
                        columns,
                        recommendations[start:start + 4]
                    ):

                        with column:

                            with st.container(border=True):

                                poster = get_poster_for_movie(movie)

                                if poster:
                                    st.image(
                                        poster,
                                        use_container_width=True
                                    )
                                else:
                                    st.markdown(
                                        """
                                        <div class="poster-placeholder">
                                            🎬<br>
                                            Poster Coming Soon
                                        </div>
                                        """,
                                        unsafe_allow_html=True
                                    )

                                st.markdown(
                                    f"**{html.escape(str(movie.get('title', 'Unknown Movie')))}**"
                                )

                                st.caption(
                                    f"📅 {movie.get('release_year', 'N/A')}"
                                )

                                st.caption(
                                    f"🌐 {movie.get('language', 'N/A')}"
                                )

                                st.caption(
                                    f"🎭 {movie.get('genre', 'N/A')}"
                                )

            elif "movie_recommendations" in st.session_state:
                st.info(
                    "No matching movies found. Try different preferences."
                )







            # NATURAL LANGUAGE MOVIE SEARCH
            st.markdown("---")
            st.subheader("🔎 Natural Language Movie Search")
            st.caption("Describe the movie you want to find.")

            search_query = st.text_input(
                "Search movies",
                placeholder="Example: Tamil action movies"
            )

            if st.button("🔍 Search Movies"):
                if search_query.strip():
                    search_results = search_movies(
                        movies,
                        search_query,
                        limit=20
                    )
                    st.session_state["movie_search_results"] = search_results
                else:
                    st.warning("Please enter a search query.")

            if "movie_search_results" in st.session_state:
                search_results = st.session_state["movie_search_results"]

                if search_results:
                    st.success(f"{len(search_results)} matching movies found!")

                    for movie in search_results:
                        st.write(
                            f"🎬 **{movie.get('title', 'Unknown')}** "
                            f"({movie.get('release_year', 'N/A')})"
                        )
                else:
                    st.info("No matching movies found. Try another search.")


    except Exception as error:
        st.error(
            f"Unable to generate recommendations: {error}"
        )


# =====================================================
# AI MOVIE ASSISTANT PAGE
# =====================================================

elif menu == "AI Movie Assistant":

    st.markdown(
        '<div class="section-tag">YOUR PERSONAL MOVIE GUIDE</div>',
        unsafe_allow_html=True
    )

    st.header("🤖 AI Movie Assistant")

    st.caption(
        "Ask me about movies, genres and available languages."
    )

    try:
        movies = get_all_movies()

        if not movies:
            st.warning("No movies are currently available.")

        else:
            question = st.text_input(
                "💬 Ask your movie question",
                placeholder="Example: Tell me about Avengers"
            )

            if st.button(
                "✨ Ask Assistant",
                type="primary",
                use_container_width=True
            ):

                if question.strip():

                    response = get_movie_assistant_response(
                        question,
                        movies
                    )

                    st.markdown("---")
                    st.subheader("🎬 Assistant Response")
                    st.write(response)

                else:
                    st.warning("Please enter your question.")

    except Exception as error:
        st.error(
            f"Unable to load AI Movie Assistant: {error}"
        )








