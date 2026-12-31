
import requests


def improve_text(text):
    url = "http://localhost:11434/api/generate"

    prompt = f"""
    You are WriteMate, a professional writing assistant.

    Improve the grammar, spelling and clarity of this text.
    Keep the original meaning unchanged.
    Return only the improved sentence.
    Do not explain anything.

    Text: {text}
    """

    try:
        response = requests.post(
            url,
            json={
                "model": "qwen2.5:0.5b",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()
        return response.json()["response"].strip()

    except requests.exceptions.ConnectionError:
        return "Error: Ollama is not running. Please open Ollama."

    except Exception as e:
        return f"Error: {e}"
