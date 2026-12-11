
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

from news_fetcher import fetch_news
from sentiment_analyzer import NewsSentimentAnalyzer
from database import save_articles

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"


def filter_recent_news(articles, days=7):
    """Remove outdated and invalid news articles."""
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=days)

    valid_articles = []
    discarded = 0

    for article in articles:
        title = (article.get("title") or "").strip()
        published_at = article.get("publishedAt")

        if not title or title.lower() in [
            "remediation page",
            "[removed]",
            "removed"
        ]:
            discarded += 1
            continue

        if not published_at:
            discarded += 1
            continue

        try:
            published_date = datetime.fromisoformat(
                published_at.replace("Z", "+00:00")
            )

            if published_date.tzinfo is None:
                published_date = published_date.replace(
                    tzinfo=timezone.utc
                )

        except (ValueError, TypeError):
            discarded += 1
            continue

        if cutoff <= published_date <= now:
            valid_articles.append(article)
        else:
            discarded += 1

    print(f"Valid recent articles: {len(valid_articles)}")
    print(f"Discarded articles: {discarded}")

    return valid_articles


def process_news():
    print("\nStarting News Sentiment Pipeline")
    print("=" * 45)

    articles = fetch_news()
    articles = filter_recent_news(articles, days=7)

    if not articles:
        print("No recent articles available.")
        return

    analyzer = NewsSentimentAnalyzer()
    processed_articles = []

    print("\nAnalyzing articles...\n")

    for article in articles:
        title = article.get("title") or ""
        description = article.get("description") or ""
        text = f"{title}. {description}"

        sentiment_result = analyzer.analyze(text)
        article["sentiment_analysis"] = sentiment_result
        processed_articles.append(article)

        print(f"Title: {title}")
        print(f"Sentiment: {sentiment_result['sentiment']}")
        print(f"Compound: {sentiment_result['compound']}")
        print("-" * 45)

    sentiment_counts = {
        "Positive": 0,
        "Negative": 0,
        "Neutral": 0
    }

    for article in processed_articles:
        sentiment = article["sentiment_analysis"]["sentiment"]
        sentiment_counts[sentiment] += 1

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    output_file = DATA_DIR / f"sentiment_news_{timestamp}.json"

    output = {
        "processed_at": datetime.now(timezone.utc).isoformat(),
        "total_articles": len(processed_articles),
        "sentiment_summary": sentiment_counts,
        "articles": processed_articles
    }

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4, ensure_ascii=False)

    print("\nSENTIMENT SUMMARY")
    print("=" * 45)

    for sentiment, count in sentiment_counts.items():
        print(f"{sentiment}: {count}")

    print(f"\nTotal processed: {len(processed_articles)}")
    print(f"Saved results: {output_file}")

    # Save analyzed articles to PostgreSQL
    print("\nSaving articles to PostgreSQL...")

    inserted, updated = save_articles(processed_articles)

    print(f"New database records: {inserted}")
    print(f"Updated database records: {updated}")

    print("\nPipeline completed successfully!")


if __name__ == "__main__":
    try:
        process_news()
    except Exception as error:
        print(f"\nPipeline failed: {error}")
