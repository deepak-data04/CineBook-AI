
import pandas as pd


def recommend_movies(movies, genre=None, language=None, release_year=None, limit=10):
    """
    Recommend movies based on the user's preferences.
    Uses the existing movie database records.
    """

    if not movies:
        return []

    df = pd.DataFrame(movies)

    if df.empty:
        return []

    # Filter by genre
    if genre and genre != "All":
        df = df[
            df["genre"].fillna("").str.contains(
                genre, case=False, regex=False
            )
        ]

    # Filter by language
    if language and language != "All":
        df = df[
            df["language"].fillna("").str.lower()
            == language.lower()
        ]

    # Filter by release year
    if release_year and release_year != "All":
        df = df[
            df["release_year"].astype(str)
            == str(release_year)
        ]

    return df.head(limit).to_dict("records")


def search_movies(movies, query, limit=20):
    """
    Search movies using natural-language keywords.
    Searches title, genre, language and release year.
    """
    if not movies or not query.strip():
        return []

    df = pd.DataFrame(movies)

    if df.empty:
        return []

    search_columns = ["title", "genre", "language", "release_year"]

    for column in search_columns:
        if column not in df.columns:
            df[column] = ""

        df[column] = df[column].fillna("").astype(str)

    keywords = query.lower().split()
    df["search_score"] = 0

    for keyword in keywords:
        for column in search_columns:
            df["search_score"] += (
                df[column].str.lower().str.contains(
                    keyword, regex=False
                ).astype(int)
            )

    results = df[df["search_score"] > 0]

    results = results.sort_values(
        by="search_score",
        ascending=False
    )

    return results.drop(
        columns=["search_score"]
    ).head(limit).to_dict("records")
