The Bass diffusion model is a way to show how new products or ideas spread in a market. It usually creates an S-shaped adoption curve, where early adopters start slow, then adoption speeds up as more people follow, and finally slows down once the market is full.

On its own, this curve only depends on fixed numbers (p, q, m, T). But in the real world, adoption is also influenced by people’s feelings and opinions. That’s where sentiment from pharma news comes in.

In this project, each news headline is scored as positive, negative, or neutral. We then calculate the average sentiment and use it as a small adjustment factor on the adoption curve.

Positive sentiment pushes adoption higher, showing faster acceptance.

Negative sentiment pulls adoption lower, showing hesitation or slower growth.

Neutral sentiment keeps the forecast unchanged.

The adjustment is simple:

Adjusted adoption = Base adoption × (1 + avg_sentiment × 0.05)


In short, sentiment acts like a boost or a brake. It doesn’t change the S-curve shape but shifts it up or down, making the forecast more realistic by including public mood.
