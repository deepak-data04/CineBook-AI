
import re


def get_movie_assistant_response(question, movies):
    """
    Search all movies in the existing database using:
    - Release year
    - Genre
    - Language
    - Movie title

    Returns every matching movie, not just the first result.
    """

    if not question or not question.strip():
        return "Please enter a movie question."

    if not movies:
        return "No movies are currently available."

    query = question.lower().strip()

    # -----------------------------------------
    # 1. Extract release year
    # -----------------------------------------
    year_match = re.search(r"\b(19\d{2}|20\d{2})\b", query)
    requested_year = year_match.group(1) if year_match else None

    # -----------------------------------------
    # 2. Identify genre keywords from database
    # -----------------------------------------
    all_genres = set()

    for movie in movies:
        genre_value = str(movie.get("genre") or "")
        for genre in re.split(r"[,/|]", genre_value):
            genre = genre.strip()
            if genre:
                all_genres.add(genre)

    requested_genres = [
        genre for genre in all_genres
        if genre.lower() in query
    ]

    # -----------------------------------------
    # 3. Identify language keywords
    # -----------------------------------------
    all_languages = {
        str(movie.get("language") or "").strip()
        for movie in movies
        if movie.get("language")
    }

    requested_languages = [
        language for language in all_languages
        if language.lower() in query
    ]

    # -----------------------------------------
    # 4. Identify movie title keywords
    # -----------------------------------------
    stop_words = {
        "tell", "me", "about", "the", "a", "an",
        "movie", "movies", "film", "films",
        "show", "all", "list", "find", "give",
        "please", "what", "is", "are", "in",
        "from", "released", "release", "year",
        "of", "for", "available", "available?"
    }

    title_words = [
        word for word in re.findall(r"[a-z0-9]+", query)
        if word not in stop_words
        and not re.fullmatch(r"(19\d{2}|20\d{2})", word)
    ]

    # Remove detected genre and language words from title search
    for value in requested_genres + requested_languages:
        for word in re.findall(r"[a-z0-9]+", value.lower()):
            title_words = [
                item for item in title_words if item != word
            ]

    # -----------------------------------------
    # 5. Filter all database movies
    # -----------------------------------------
    matching_movies = []

    for movie in movies:

        title = str(movie.get("title") or "").lower()
        genre = str(movie.get("genre") or "").lower()
        language = str(movie.get("language") or "").lower()
        release_year = str(movie.get("release_year") or "").strip()

        # Year filter
        if requested_year and release_year != requested_year:
            continue

        # Genre filter
        if requested_genres:
            if not any(item.lower() in genre for item in requested_genres):
                continue

        # Language filter
        if requested_languages:
            if not any(item.lower() == language for item in requested_languages):
                continue

        # Title filter only when there is no year, genre or language filter
        if not requested_year and not requested_genres and not requested_languages:
            if title_words and not any(word in title for word in title_words):
                continue

        matching_movies.append(movie)

    # -----------------------------------------
    # 6. Return all matching movies
    # -----------------------------------------
    if not matching_movies:
        return (
            "Sorry! No matching movies found in our database. "
            "Try another movie title, genre, language or year."
        )

    response = [
        f"🎬 Found {len(matching_movies)} matching movies!\n"
    ]

    for index, movie in enumerate(matching_movies, start=1):
        response.append(
            f"\n{index}. 🎥 {movie.get('title', 'Unknown Movie')}"
            f"\n   📅 Release Year: {movie.get('release_year', 'N/A')}"
            f"\n   🌐 Language: {movie.get('language', 'N/A')}"
            f"\n   🎭 Genre: {movie.get('genre', 'N/A')}"
        )

    return "\n".join(response)
