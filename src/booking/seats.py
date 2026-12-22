
from src.database.connection import get_connection


def get_all_seats(movie_id, show_id):

    if not movie_id or not show_id:
        return []

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        # Create 650 seats for this movie and show
        seat_rows = []

        for row in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            for number in range(1, 26):
                seat_rows.append(
                    (movie_id, show_id, f"{row}{number}")
                )

        insert_query = """
            INSERT IGNORE INTO movie_show_seats
            (movie_id, show_id, seat_number)
            VALUES (%s, %s, %s)
        """

        cursor.executemany(insert_query, seat_rows)
        connection.commit()

        # Fetch seats
        select_query = """
            SELECT id, movie_id, show_id, seat_number, status
            FROM movie_show_seats
            WHERE movie_id = %s AND show_id = %s
            ORDER BY seat_number
        """

        cursor.execute(select_query, (movie_id, show_id))

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def update_seat_status(movie_id, show_id, seat_numbers, status):

    if not seat_numbers:
        return

    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
            UPDATE movie_show_seats
            SET status = %s
            WHERE movie_id = %s
              AND show_id = %s
              AND seat_number = %s
        """

        values = [
            (status, movie_id, show_id, seat)
            for seat in seat_numbers
        ]

        cursor.executemany(query, values)
        connection.commit()

    finally:
        cursor.close()
        connection.close()
