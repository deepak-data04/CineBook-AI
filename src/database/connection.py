
import mysql.connector
from dotenv import load_dotenv
import os
from pathlib import Path


# Load environment variables
PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")


def get_connection():

    connection = mysql.connector.connect(

        host=os.getenv("DB_HOST", "localhost"),

        user=os.getenv("DB_USER", "root"),

        password=os.getenv("DB_PASSWORD", ""),

        database=os.getenv("DB_NAME", "cinebook_ai"),

        port=int(os.getenv("DB_PORT", "3306"))

    )

    return connection
