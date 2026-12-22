
import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:latest"


def ask_movie_assistant(question, movies=None):
    """
    Generate movie-related answers using local Ollama Llama 3.2.
    """

    if not question or not question.strip():
        return "Please enter a question."

    movie_context = ""

    if movies:
        movie_context = "\n".join(
            [
                f"{movie.get('title', 'Unknown')} - "
                f"{movie.get('release_year', 'N/A')} - "
                f"{movie.get('genre', 'N/A')} - "
                f"{movie.get('language', 'N/A')}"
                for movie in movies[:100]
            ]
        )

    prompt = f"""
You are CineBook AI, a helpful movie assistant.

Answer the user's movie-related question clearly and briefly.
Use the available movie database context when relevant.
Do not invent database movie details.
If the information is unavailable, say so.

MOVIE DATABASE:
{movie_context}

USER QUESTION:
{question}

ANSWER:
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()
        return result.get("response", "No response received.")

    except requests.exceptions.ConnectionError:
        return "Ollama is not running. Please start Ollama."

    except requests.exceptions.Timeout:
        return "The response took too long. Please try again."

    except requests.exceptions.RequestException as error:
        return f"Unable to connect to Ollama: {error}"
