from src.database.connection import get_connection


def get_showtimes(theatre_name):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
                SELECT s.show_time, \
                       CASE s.show_time \
                           WHEN '10:00 AM' THEN 1 \
                           WHEN '1:30 PM' THEN 2 \
                           WHEN '4:30 PM' THEN 3 \
                           WHEN '7:30 PM' THEN 4 \
                           WHEN '10:30 PM' THEN 5 \
                           ELSE 6 \
                           END AS sort_order
                FROM shows s
                         JOIN theatres t
                              ON s.theatre_id = t.theatre_id
                WHERE t.theatre_name = %s
                GROUP BY s.show_time
                ORDER BY sort_order \
                """

        cursor.execute(query, (theatre_name,))
        results = cursor.fetchall()

        return [row["show_time"] for row in results]

    finally:
        cursor.close()
        connection.close()


def get_show_id(theatre_name, showtime):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT show_id
            FROM shows s
            JOIN theatres t
                ON s.theatre_id = t.theatre_id
            WHERE t.theatre_name = %s
              AND s.show_time = %s
            LIMIT 1
        """

        cursor.execute(query, (theatre_name, showtime))
        result = cursor.fetchone()

        return result["show_id"] if result else None

    finally:
        cursor.close()
        connection.close()