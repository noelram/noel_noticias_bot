import os
import feedparser
import requests

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

# Personaliza tus fuentes RSS por categoría
FEEDS = {
    "Ciencia y Tecnología": [
        "https://feeds.feedburner.com/xataka2",
        "https://www.genbeta.com/feedburner.xml",
    ],
    "Internacional": [
        "https://feeds.bbci.co.uk/mundo/rss.xml",
    ],
}

# Opcional: si dejas la lista vacía [], envía las últimas noticias sin filtrar
KEYWORDS = []  # Ejemplo: ["inteligencia artificial", "azure", ".net", "espacio"]
MAX_PER_CATEGORY = 5


def matches_keywords(text: str) -> bool:
    if not KEYWORDS:
        return True
    text_lower = text.lower()
    return any(kw.lower() in text_lower for kw in KEYWORDS)


def build_message() -> str:
    lines = ["<b>📰 Resumen Diario de Noticias</b>\n"]

    for category, urls in FEEDS.items():
        items = []
        for url in urls:
            feed = feedparser.parse(url)
            for entry in feed.entries:
                title = entry.get("title", "").strip()
                link = entry.get("link", "").strip()
                summary = entry.get("summary", "").strip()

                if title and link and matches_keywords(f"{title} {summary}"):
                    # Escapar caracteres problemáticos para HTML
                    safe_title = (
                        title.replace("&", "&amp;")
                        .replace("<", "&lt;")
                        .replace(">", "&gt;")
                    )
                    items.append(f'• <a href="{link}">{safe_title}</a>')

                if len(items) >= MAX_PER_CATEGORY:
                    break
            if len(items) >= MAX_PER_CATEGORY:
                break

        if items:
            lines.append(f"<b>{category}</b>")
            lines.extend(items)
            lines.append("")

    return "\n".join(lines).strip()


def send_telegram_message(text: str) -> None:
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    # Telegram permite máx. 4096 caracteres por mensaje
    chunks = [text[i : i + 4000] for i in range(0, len(text), 4000)]

    for chunk in chunks:
        payload = {
            "chat_id": CHAT_ID,
            "text": chunk,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        response = requests.post(url, json=payload, timeout=15)
        response.raise_for_status()


if __name__ == "__main__":
    message = build_message()
    if message:
        send_telegram_message(message)
