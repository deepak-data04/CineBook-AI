
from src.database.connection import get_connection

def get_all_movies():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                movie_id,
                title,
                release_year,
                language,
                genre
            FROM movies
            ORDER BY title ASC
        """)

        movies = cursor.fetchall()

        return movies

    finally:
        cursor.close()
        connection.close()
