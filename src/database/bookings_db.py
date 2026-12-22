
from src.database.connection import get_connection


def save_booking(booking):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        movie_id = booking["movie_id"]
        show_id = booking["show_id"]
        selected_seats = booking["selected_seats"]

        if isinstance(selected_seats, list):
            seat_list = selected_seats
            seats_text = ", ".join(selected_seats)
        else:
            seats_text = str(selected_seats)
            seat_list = [
                seat.strip()
                for seat in seats_text.split(",")
                if seat.strip()
            ]

        if not seat_list:
            raise ValueError("Please select at least one seat.")

        # Check seat availability
        placeholders = ", ".join(["%s"] * len(seat_list))

        check_query = f"""
            SELECT seat_number
            FROM movie_show_seats
            WHERE movie_id = %s
              AND show_id = %s
              AND seat_number IN ({placeholders})
              AND status = 'Available'
            FOR UPDATE
        """

        cursor.execute(
            check_query,
            (movie_id, show_id, *seat_list)
        )

        available_seats = {
            row[0] for row in cursor.fetchall()
        }

        if available_seats != set(seat_list):
            raise ValueError(
                "Some selected seats are already booked. Please select again."
            )

        # Save booking
        insert_query = """
            INSERT INTO bookings
            (
                movie_id,
                show_id,
                selected_seats,
                total_tickets,
                total_amount,
                theatre,
                showtime
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            insert_query,
            (
                movie_id,
                show_id,
                seats_text,
                booking["total_tickets"],
                booking["total_amount"],
                booking["theatre"],
                booking["showtime"]
            )
        )

        booking_id = cursor.lastrowid

        # Mark selected seats as booked
        update_query = f"""
            UPDATE movie_show_seats
            SET status = 'Booked'
            WHERE movie_id = %s
              AND show_id = %s
              AND seat_number IN ({placeholders})
        """

        cursor.execute(
            update_query,
            (movie_id, show_id, *seat_list)
        )

        connection.commit()

        return booking_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_all_bookings():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT
                b.booking_id,
                b.movie_id,
                COALESCE(m.title, old_movie.title) AS movie_name,
                b.show_id,
                b.selected_seats,
                b.total_tickets,
                b.total_amount,
                b.booking_status,
                b.booking_time,
                b.theatre,
                b.showtime
            FROM bookings b
            LEFT JOIN movies m
                ON b.movie_id = m.movie_id
            LEFT JOIN shows s
                ON b.show_id = s.show_id
            LEFT JOIN movies old_movie
                ON s.movie_id = old_movie.movie_id
            ORDER BY b.booking_time DESC
        """

        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()
