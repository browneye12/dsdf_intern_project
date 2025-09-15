# streamlit_app.py
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from io import StringIO
from pathlib import Path

st.set_page_config(page_title="DSDF Demo: Pharma News → Adoption", layout="wide")
st.title("📈 DSDF Demo — Pharma News Sentiment → Adoption Forecast")

# --- Utility: sentiment function (same logic as day1) ---
positive_words = [
    "approve", "approval", "approved", "growth", "success", "positive",
    "gain", "expands", "expansion", "benefit", "strong", "upgrade"
]
negative_words = [
    "delay", "delayed", "decline", "loss", "negative", "failure",
    "risk", "safety", "adverse", "issue", "issues", "constraint", "constraints", "dispute"
]

def get_sentiment(text: str) -> int:
    text_l = str(text).lower()
    pos = any(w in text_l for w in positive_words)
    neg = any(w in text_l for w in negative_words)
    if pos and not neg:
        return 1
    if neg and not pos:
        return -1
    return 0

# --- Upload or auto-load ---
st.sidebar.header("Input")
uploaded = st.sidebar.file_uploader("Upload pharma news CSV (must contain 'headline' column)", type=["csv"])

default_loaded = False
if uploaded is not None:
    df = pd.read_csv(uploaded)
    st.sidebar.success("Uploaded file loaded.")
else:
    # try to auto-load generated output if exists
    if Path("news_with_sentiment.csv").exists():
        df = pd.read_csv("news_with_sentiment.csv")
        st.sidebar.info("Loaded local news_with_sentiment.csv")
        default_loaded = True
    elif Path("dummy_pharma_news.csv").exists():
        df = pd.read_csv("dummy_pharma_news.csv")
        st.sidebar.info("Loaded local dummy_pharma_news.csv (no sentiment yet)")
        default_loaded = True
    else:
        st.info("Upload a CSV or place dummy_pharma_news.csv in the folder to get started.")
        st.stop()

# Ensure 'sentiment' column present, else compute it
if "sentiment" not in df.columns:
    if "headline" not in df.columns:
        st.error("CSV must contain a 'headline' column.")
        st.stop()
    df["sentiment"] = df["headline"].apply(get_sentiment)
    st.sidebar.warning("Sentiment column added automatically (keyword lookup).")

# Show top controls
st.sidebar.markdown("---")
st.sidebar.subheader("Bass Model Parameters")
p = st.sidebar.number_input("p (innovation)", value=0.03, min_value=0.0, max_value=1.0, step=0.01)
q = st.sidebar.number_input("q (imitation)", value=0.38, min_value=0.0, max_value=1.0, step=0.01)
m = st.sidebar.number_input("m (market size)", value=10000, min_value=1, step=100)
T = st.sidebar.number_input("T (time periods)", value=20, min_value=1, max_value=200, step=1)

# Main layout
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("News with Sentiment")
    st.dataframe(df, use_container_width=True)

    # show counts
    counts = df["sentiment"].value_counts().reindex([-1,0,1], fill_value=0)
    st.write("### Sentiment counts")
    st.write(f"Negative (-1): {counts[-1]}  •  Neutral (0): {counts[0]}  •  Positive (1): {counts[1]}")

with col2:
    st.subheader("Sentiment Distribution")
    fig, ax = plt.subplots()
    ax.bar(["Negative (-1)", "Neutral (0)", "Positive (1)"], counts.values)
    ax.set_ylabel("Number of headlines")
    ax.set_title("Sentiment distribution")
    st.pyplot(fig)

# --- Compute Bass diffusion ---
st.markdown("---")
st.subheader("Adoption Forecast")

avg_sentiment = float(df["sentiment"].mean())
sentiment_factor = 1.0 + (avg_sentiment * 0.05)  # small multiplier per spec

st.write(f"Average sentiment: **{avg_sentiment:.3f}**")
st.write(f"Sentiment factor applied to adoption: **{sentiment_factor:.3f}**")

# Bass model iterative calculation (cumulative adopters per period)
def bass_cumulative(p, q, m, T):
    adopters = []
    N = 0.0
    for t in range(1, int(T) + 1):
        # new adopters at t
        new = (p + q * (N / m)) * (m - N)
        N = N + new
        adopters.append(N)
    return np.array(adopters)

base_adopters = bass_cumulative(p, q, m, T)
adj_adopters = base_adopters * sentiment_factor

# Plot both curves
fig2, ax2 = plt.subplots(figsize=(8,4))
ax2.plot(range(1, int(T)+1), base_adopters, marker='o', label='Base (no sentiment)')
ax2.plot(range(1, int(T)+1), adj_adopters, marker='o', linestyle='--', label='Sentiment-adjusted')
ax2.set_xlabel("Time period")
ax2.set_ylabel("Cumulative adopters")
ax2.set_title("Bass Diffusion: Base vs Sentiment-Adjusted")
ax2.legend()
st.pyplot(fig2)

# Show final numeric comparatives
st.write("### Key numbers (final period)")
st.write(f"Base final cumulative adopters: **{base_adopters[-1]:.0f}**")
st.write(f"Adjusted final cumulative adopters: **{adj_adopters[-1]:.0f}**")
st.write(f"Absolute change: **{adj_adopters[-1] - base_adopters[-1]:.0f}**  ({(adj_adopters[-1]/base_adopters[-1]-1)*100:.2f}% change)")

# Optional: Export adjusted forecast to CSV
if st.button("Export adjusted forecast to CSV"):
    out_df = pd.DataFrame({
        "period": list(range(1, int(T)+1)),
        "base_cumulative": base_adopters,
        "adjusted_cumulative": adj_adopters
    })
    out_df.to_csv("adoption_forecast_adjusted.csv", index=False)
    st.success("Saved adoption_forecast_adjusted.csv")
