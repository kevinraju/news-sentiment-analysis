
import pandas as pd
from pathlib import Path

# Locate the labelled dataset
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "event_impact_labeled.csv"
)


def evaluate_sentiment():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    # Remove rows without manual labels
    df = df.dropna(
        subset=["vader_sentiment", "event_impact"]
    )

    # Normalize labels
    df["vader_sentiment"] = (
        df["vader_sentiment"].str.strip().str.title()
    )

    df["event_impact"] = (
        df["event_impact"].str.strip().str.title()
    )

    print("\nDATASET SUMMARY")
    print("----------------------------")
    print(f"Total labelled articles: {len(df)}")

    print("\nVADER vs Human Labels")
    print("----------------------------")

    correct = (
        df["vader_sentiment"] == df["event_impact"]
    ).sum()

    accuracy = correct / len(df)

    print(f"Correct predictions: {correct}")
    print(f"Incorrect predictions: {len(df) - correct}")
    print(f"Accuracy: {accuracy:.2%}")

    print("\nCONFUSION MATRIX")
    print("----------------------------")

    confusion = pd.crosstab(
        df["event_impact"],
        df["vader_sentiment"],
        rownames=["Human event impact"],
        colnames=["VADER prediction"],
        dropna=False
    )

    print(confusion)

    print("\nCLASSIFICATION REPORT")
    print("----------------------------")

    from sklearn.metrics import classification_report

    print(
        classification_report(
            df["event_impact"],
            df["vader_sentiment"],
            labels=["Positive", "Negative", "Neutral"],
            zero_division=0
        )
    )


if __name__ == "__main__":
    evaluate_sentiment()
