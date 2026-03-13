import os
import requests
from pathlib import Path

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "meta-llama/llama-3.1-8b-instruct"


def _load_system_prompt() -> str:
    base = Path(__file__).resolve().parent
    path = base / "system_prompt.txt"
    try:
        return path.read_text(encoding="utf-8").strip()
    except Exception:
        return (
            "Kamu adalah asisten berita profesional. Rangkum artikel berita berikut dalam Bahasa Indonesia, "
            "maksimal 4 kalimat. Fokus pada: apa yang terjadi, siapa yang terlibat, mengapa penting. "
            "Hindari opini. Hanya keluarkan ringkasan, tanpa preamble."
        )


def summarize_article(title: str, content: str) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        return "Error: OPENROUTER_API_KEY tidak diatur."
    system_prompt = _load_system_prompt()
    user_content = f"Judul: {title}\n\nIsi (potongan):\n{content[:2500]}"
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        "max_tokens": 256,
        "temperature": 0.3,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5000",
    }
    try:
        resp = requests.post(OPENROUTER_URL, json=payload, headers=headers, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        choice = data.get("choices", [{}])[0]
        summary = (choice.get("message", {}) or {}).get("content", "").strip()
        return summary or "Ringkasan tidak tersedia."
    except requests.exceptions.RequestException as e:
        return f"Error API: {str(e)}"
    except (KeyError, IndexError, TypeError) as e:
        return f"Error parsing: {str(e)}"
