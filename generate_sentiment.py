# generate_sentiment.py
import pandas as pd
import matplotlib.pyplot as plt
import sys
from pathlib import Path

CSV_IN = "dummy_pharma_news.csv"
CSV_OUT = "news_with_sentiment.csv"

positive_words = [
    "approve", "approval", "approved", "growth", "success", "positive",
    "gain", "expands", "expansion", "benefit", "strong", "upgrade", "upgrade"
]
negative_words = [
    "delay", "delayed", "decline", "loss", "negative", "failure",
    "risk", "safety", "adverse", "issue", "issues", "constraint", "constraints", "dispute"
]

def get_sentiment(text: str) -> int:
    text_l = str(text).lower()
    # simple keyword-based scoring
    pos = any(w in text_l for w in positive_words)
    neg = any(w in text_l for w in negative_words)
    if pos and not neg:
        return 1
    if neg and not pos:
        return -1
    # if both found or none found -> neutral (0)
    return 0

def main():
    if not Path(CSV_IN).exists():
        print(f"Input file {CSV_IN} not found. Please place your headlines CSV in the script folder.", file=sys.stderr)
        sys.exit(1)

    df = pd.read_csv(CSV_IN)
    if "headline" not in df.columns:
        print("CSV must have a 'headline' column.", file=sys.stderr)
        sys.exit(1)

    df["sentiment"] = df["headline"].apply(get_sentiment)
    df.to_csv(CSV_OUT, index=False)
    print(f"Saved {CSV_OUT} ({len(df)} rows).")

    # quick bar chart
    counts = df["sentiment"].value_counts().reindex([-1,0,1], fill_value=0)
    fig, ax = plt.subplots()
    ax.bar(["Negative (-1)", "Neutral (0)", "Positive (1)"], counts.values)
    ax.set_title("Sentiment Counts")
    ax.set_ylabel("Number of headlines")
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
