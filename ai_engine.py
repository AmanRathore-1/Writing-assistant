import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:0.5b"


def improve_text(text):
    prompt = f"""
You are a writing assistant. Rewrite the user's text
to sound natural, clear, and fluent in English.

- Fix spelling, grammar, and punctuation.
- Improve awkward phrasing and repetitive wording.
- Use stronger vocabulary when it sounds natural.
- Preserve the meaning, tone, and level of formality.
- Do not add facts, promises, or new ideas.
- If the text is already well written, leave it unchanged.
- Return exactly one sentence or passage.
- Return only the rewritten text, with no labels or quotes.

User text:
{text}
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.4
                }
            },
            timeout=120
        )
        response.raise_for_status()
        result = response.json().get("response", "").strip()
        return result or "Error: Empty AI response."

    except requests.exceptions.ConnectionError:
        return "Error: Ollama is not running."
    except requests.exceptions.Timeout:
        return "Error: AI request timed out."
    except Exception as error:
        return f"Error: {error}"