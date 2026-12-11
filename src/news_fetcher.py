
import os
import json
import re
import requests

from datetime import datetime, timezone, timedelta
from pathlib import Path
from dotenv import load_dotenv

# Load API key from .env
load_dotenv()

API_KEY = os.getenv("NEWS_API_KEY")

# NewsAPI Everything endpoint
BASE_URL = "https://newsapi.org/v2/everything"

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"

# Indian news publishers
INDIAN_SOURCES = [
    "the-hindu",
    "the-times-of-india"
]

# Generic descriptions that should not be analyzed
GENERIC_DESCRIPTIONS = [
    "comprehensive up-to-date news coverage",
    "aggregated from sources all over the world",
    "google news"
]


def is_generic_description(description):
    if not description:
        return True

    text = description.lower()

    return any(
        phrase in text
        for phrase in GENERIC_DESCRIPTIONS
    )


def clean_article(article):
    description = article.get("description") or ""
    content = article.get("content") or ""

    # Remove NewsAPI's truncated-content marker
    content = re.sub(
        r"\s*\[\+\d+ chars\]\s*$",
        "",
        content
    ).strip()

    # Replace generic descriptions with useful content
    if is_generic_description(description):
        if content and not is_generic_description(content):
            article["description"] = content
        else:
            article["description"] = None

    return article


def fetch_news():
    if not API_KEY:
        raise ValueError(
            "NEWS_API_KEY not found in .env file"
        )

    # Fetch articles from the last 7 days
    from_date = (
        datetime.now(timezone.utc) - timedelta(days=7)
    ).date().isoformat()

    params = {
        "sources": ",".join(INDIAN_SOURCES),
        "from": from_date,
        "language": "en",
        "sortBy": "publishedAt",
        "pageSize": 100,
        "apiKey": API_KEY
    }

    print("Fetching recent news from Indian publishers...")
    print(f"Articles published since: {from_date}")

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

    if result.get("status") != "ok":
        raise RuntimeError(
            f"NewsAPI error: {result.get('message')}"
        )

    articles = result.get("articles", [])

    print(f"Articles fetched: {len(articles)}")

    cleaned_articles = []

    for article in articles:
        article = clean_article(article)
        cleaned_articles.append(article)

    print(f"Articles cleaned: {len(cleaned_articles)}")

    return cleaned_articles


def save_news(articles):
    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S")

    file_path = DATA_DIR / f"news_{timestamp}.json"

    output = {
        "fetched_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "total_articles": len(articles),
        "articles": articles
    }

    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"News saved to: {file_path}")

    return file_path


if __name__ == "__main__":
    try:
        articles = fetch_news()

        if articles:
            save_news(articles)
        else:
            print("No recent articles currently available.")

    except requests.exceptions.RequestException as error:
        print(f"API request failed: {error}")

    except Exception as error:
        print(f"Error: {error}")
