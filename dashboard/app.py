
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import text

from src.database import engine

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="News Sentiment Dashboard",
    page_icon="📰",
    layout="wide"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data(ttl=60)
def load_articles():
    query = """
        SELECT
            id,
            source,
            title,
            description,
            url,
            published_at,
            sentiment,
            positive,
            negative,
            neutral,
            compound
        FROM news_articles
        ORDER BY published_at DESC
    """

    with engine.connect() as connection:
        df = pd.read_sql(text(query), connection)

    return df


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

st.title("📰 Real-Time News Sentiment Dashboard")
st.caption("News collection, sentiment analysis and PostgreSQL analytics")

try:
    df = load_articles()

    if df.empty:
        st.warning("No articles found in the database.")
        st.stop()

    # --------------------------------------------------
    # SIDEBAR FILTERS
    # --------------------------------------------------

    st.sidebar.header("Dashboard Filters")

    sentiments = sorted(df["sentiment"].dropna().unique())

    selected_sentiments = st.sidebar.multiselect(
        "Filter by sentiment",
        options=sentiments,
        default=sentiments
    )

    sources = sorted(df["source"].dropna().unique())

    selected_sources = st.sidebar.multiselect(
        "Filter by news source",
        options=sources,
        default=sources
    )

    filtered_df = df[
        df["sentiment"].isin(selected_sentiments)
        & df["source"].isin(selected_sources)
    ]

    # --------------------------------------------------
    # METRICS
    # --------------------------------------------------

    st.subheader("News Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Articles", len(filtered_df))
    col2.metric(
        "Positive",
        int((filtered_df["sentiment"] == "Positive").sum())
    )
    col3.metric(
        "Negative",
        int((filtered_df["sentiment"] == "Negative").sum())
    )
    col4.metric(
        "Neutral",
        int((filtered_df["sentiment"] == "Neutral").sum())
    )

    st.divider()

    # --------------------------------------------------
    # SENTIMENT CHARTS
    # --------------------------------------------------

    st.subheader("Sentiment Analysis")

    chart_col1, chart_col2 = st.columns(2)

    sentiment_counts = (
        filtered_df["sentiment"]
        .value_counts()
        .rename_axis("Sentiment")
        .reset_index(name="Articles")
    )

    with chart_col1:
        fig_pie = px.pie(
            sentiment_counts,
            names="Sentiment",
            values="Articles",
            title="Sentiment Distribution",
            hole=0.4
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with chart_col2:
        fig_bar = px.bar(
            sentiment_counts,
            x="Sentiment",
            y="Articles",
            color="Sentiment",
            title="Articles by Sentiment",
            text="Articles"
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.divider()

    # --------------------------------------------------
    # SENTIMENT TREND
    # --------------------------------------------------

    st.subheader("Sentiment Trends Over Time")

    trend_df = filtered_df.dropna(
        subset=["published_at", "sentiment"]
    ).copy()

    if not trend_df.empty:
        trend_df["Date"] = (
            pd.to_datetime(trend_df["published_at"])
            .dt.date
        )

        daily_counts = (
            trend_df.groupby(["Date", "sentiment"])
            .size()
            .reset_index(name="Articles")
        )

        fig_trend = px.line(
            daily_counts,
            x="Date",
            y="Articles",
            color="sentiment",
            markers=True,
            title="Daily News Sentiment"
        )

        st.plotly_chart(fig_trend, use_container_width=True)

    st.divider()

    # --------------------------------------------------
    # ARTICLE EXPLORER
    # --------------------------------------------------

    st.subheader("Article Explorer")

    search_term = st.text_input(
        "Search article titles",
        placeholder="Enter a keyword..."
    )

    article_df = filtered_df.copy()

    if search_term:
        article_df = article_df[
            article_df["title"].str.contains(
                search_term,
                case=False,
                na=False
            )
        ]

    st.caption(f"Showing {len(article_df)} articles")

    display_df = article_df[
        [
            "published_at",
            "source",
            "title",
            "sentiment",
            "compound",
            "url"
        ]
    ].copy()

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "published_at": st.column_config.DatetimeColumn(
                "Published At",
                format="DD MMM YYYY, HH:mm"
            ),
            "compound": st.column_config.NumberColumn(
                "Compound Score",
                format="%.4f"
            ),
            "url": st.column_config.LinkColumn(
                "Article Link",
                display_text="Open Article"
            )
        }
    )

    st.caption(
        "Sentiment scores are experimental and should not be "
        "treated as financial advice or investment signals."
    )

    if st.button("Refresh dashboard"):
        st.cache_data.clear()
        st.rerun()

except Exception as error:
    st.error(f"Dashboard error: {error}")
    st.info(
        "Check that PostgreSQL is running and the database "
        "connection settings in your .env file are correct."
    )
