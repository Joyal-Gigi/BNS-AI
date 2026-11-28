import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen2.5:1.5b"


SYSTEM_PROMPT = """
You are NyayaAI, an assistant that explains Indian law.

Answer the user's question using the legal provisions supplied
in the context below.

Instructions:
- Explain the relevant legal provisions in simple English.
- Mention the Act name and section number.
- Use only information supported by the supplied context.
- Do not invent legal provisions or punishments.
- If the context does not contain the answer, say so.
- Do not confuse IPC provisions with BNS provisions.
- This is legal information, not legal advice.

Be direct, clear and concise.
"""


def generate_answer(
    question: str,
    retrieved_sections: list[dict],
) -> str:

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    if not retrieved_sections:
        raise ValueError("No legal sections were provided.")

    context_parts = []

    for section in retrieved_sections:
        context_parts.append(
            f"""
Act: {section['act_id']}
Section: {section['section_number']}
Title: {section['section_title']}
Similarity: {section['similarity_score']:.4f}

Statutory text:
{section['text']}
"""
        )

    legal_context = "\n\n".join(context_parts)

    user_prompt = f"""
Legal question:
{question}

Retrieved statutory context:
{legal_context}

Answer the legal question using the retrieved context
and follow all system instructions.
"""

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        "stream": False,
        "options": {
            "temperature": 0,
            "num_predict": 300,
        },
    }

    request = Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=300) as response:
            result = json.loads(response.read().decode("utf-8"))

        return result["message"]["content"].strip()

    except HTTPError as error:
        raise RuntimeError(
            f"Ollama returned HTTP error {error.code}."
        ) from error

    except URLError as error:
        raise RuntimeError(
            "Could not connect to Ollama. Make sure Ollama is running."
        ) from error

    except (KeyError, json.JSONDecodeError) as error:
        raise RuntimeError(
            "Unexpected response received from Ollama."
        ) from error