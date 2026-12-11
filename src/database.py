
import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    Float,
    DateTime,
)
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.engine import URL

# Load environment variables
load_dotenv()

# PostgreSQL connection configuration
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME"),
)

# Create database engine
engine = create_engine(DATABASE_URL, echo=False)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

Base = declarative_base()


# News articles database table
class NewsArticle(Base):
    __tablename__ = "news_articles"

    id = Column(Integer, primary_key=True, index=True)

    source = Column(String(255))
    author = Column(String(255))
    title = Column(Text, nullable=False)
    description = Column(Text)

    url = Column(Text, unique=True, nullable=False)
    url_to_image = Column(Text)

    published_at = Column(DateTime(timezone=True))

    sentiment = Column(String(50))
    positive = Column(Float)
    negative = Column(Float)
    neutral = Column(Float)
    compound = Column(Float)

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


# Create database tables
def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


# Test PostgreSQL connection
def test_connection():
    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")

        print("PostgreSQL connection successful!")
        return True

    except Exception as error:
        print(f"Database connection failed: {error}")
        return False


# Save analyzed news articles
def save_articles(articles):
    session = SessionLocal()

    inserted = 0
    updated = 0

    try:
        for article in articles:

            url = article.get("url")

            if not url:
                continue

            source_data = article.get("source") or {}
            sentiment_data = article.get("sentiment_analysis") or {}

            published_at = article.get("publishedAt")

            if published_at:
                published_at = datetime.fromisoformat(
                    published_at.replace("Z", "+00:00")
                )

            existing = session.query(NewsArticle).filter_by(
                url=url
            ).first()

            if existing:
                news = existing
                updated += 1
            else:
                news = NewsArticle(url=url)
                session.add(news)
                inserted += 1

            news.source = (
                source_data.get("name")
                if isinstance(source_data, dict)
                else str(source_data)
            )

            news.author = article.get("author")
            news.title = article.get("title") or "Untitled"
            news.description = article.get("description")
            news.url_to_image = article.get("urlToImage")
            news.published_at = published_at

            news.sentiment = sentiment_data.get("sentiment")
            news.positive = sentiment_data.get("positive")
            news.negative = sentiment_data.get("negative")
            news.neutral = sentiment_data.get("neutral")
            news.compound = sentiment_data.get("compound")

        session.commit()

        print(
            f"Saved articles successfully! "
            f"Inserted: {inserted}, Updated: {updated}"
        )

        return inserted, updated

    except Exception as error:
        session.rollback()
        print(f"Error saving articles: {error}")
        raise

    finally:
        session.close()
if __name__ == "__main__":
    if test_connection():
        create_tables()
