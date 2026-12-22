from src.database.connection import get_connection

def get_all_theatres():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                theatre_id,
                theatre_name
            FROM theatres
            ORDER BY theatre_name ASC
        """)

        theatres = cursor.fetchall()

        return theatres

    finally:
        cursor.close()
        connection.close()
