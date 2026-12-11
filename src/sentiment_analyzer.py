
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


class NewsSentimentAnalyzer:

    def __init__(self):
        self.analyzer = SentimentIntensityAnalyzer()

    def analyze(self, text):

        if not text or not text.strip():
            text = ""

        scores = self.analyzer.polarity_scores(text)

        compound = scores["compound"]

        if compound >= 0.05:
            sentiment = "Positive"

        elif compound <= -0.05:
            sentiment = "Negative"

        else:
            sentiment = "Neutral"

        return {
            "sentiment": sentiment,
            "positive": scores["pos"],
            "negative": scores["neg"],
            "neutral": scores["neu"],
            "compound": compound
        }


if __name__ == "__main__":

    analyzer = NewsSentimentAnalyzer()

    test_articles = [
        "Indian stock markets surge as investors celebrate strong economic growth.",
        "Major company reports massive losses amid economic uncertainty.",
        "Government announces a new policy for the financial sector."
    ]

    for article in test_articles:

        result = analyzer.analyze(article)

        print("\nArticle:", article)
        print("Sentiment:", result["sentiment"])
        print("Scores:", result)
