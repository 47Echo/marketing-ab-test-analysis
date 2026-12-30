"""Marketing A/B test analysis: do ads drive incremental conversions?

Dataset: Kaggle "Marketing A/B Testing" (faviovaz/marketing-ab-testing, CC0).
Download marketing_AB.csv from Kaggle and place it in data/ (or next to
this script), then run:

    pip install -r requirements.txt
    python analysis.py

The analysis covers data-quality checks, conversion rates, a two-proportion
z-test (SciPy), an ad-exposure breakdown, and a break-even sensitivity
analysis. Figures are written to figures/.
"""
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import norm

BASE = Path(__file__).resolve().parent


def load_data() -> pd.DataFrame:
    for candidate in [BASE / "data" / "marketing_AB.csv", BASE / "marketing_AB.csv"]:
        if candidate.exists():
            df = pd.read_csv(candidate)
            break
    else:
        raise FileNotFoundError(
            "marketing_AB.csv not found. Download it from "
            "https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing "
            "and place it in the data/ folder."
        )
    df.columns = [c.strip().replace(" ", "_") for c in df.columns]
    return df.loc[:, ~df.columns.str.startswith("Unnamed")]


def main() -> None:
    df = load_data()

    # --- 1. Data-quality checks -------------------------------------------
    print(f"Rows: {len(df):,}  Columns: {list(df.columns)}")
    print(f"Missing values: {int(df.isna().sum().sum())}")
    print(f"Duplicated user_id: {int(df['user_id'].duplicated().sum())}")

    # --- 2. Conversion rate by group --------------------------------------
    summary = df.groupby("test_group")["converted"].agg(
        users="count", conversions="sum", conversion_rate="mean"
    )
    print("\nConversion by group:")
    print(summary)

    ad = df[df["test_group"] == "ad"]["converted"]
    psa = df[df["test_group"] == "psa"]["converted"]
    x1, n1 = int(ad.sum()), len(ad)
    x2, n2 = int(psa.sum()), len(psa)
    p1, p2 = x1 / n1, x2 / n2
    lift = p1 - p2
    print(f"\nAd {p1:.2%} vs PSA {p2:.2%}: lift {lift * 100:.3f} pp "
          f"({lift / p2:.1%} relative)")

    # --- 3. Two-proportion z-test -----------------------------------------
    # Null hypothesis: ads have no effect, so both groups share one rate.
    p_pool = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    z = lift / se
    p_value = 2 * norm.sf(abs(z))
    se_ci = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    low, high = lift - 1.96 * se_ci, lift + 1.96 * se_ci
    print(f"z = {z:.2f}, p-value = {p_value:.3e}")
    print(f"95% CI for lift: {low * 100:.3f} to {high * 100:.3f} pp")

    # --- 4. Ad-exposure breakdown (observational, not causal) -------------
    ad_df = df[df["test_group"] == "ad"].copy()
    bins = [0, 1, 5, 10, 20, 50, 100, float("inf")]
    labels = ["1", "2-5", "6-10", "11-20", "21-50", "51-100", "100+"]
    ad_df["ads_bucket"] = pd.cut(ad_df["total_ads"], bins=bins, labels=labels)
    exposure = ad_df.groupby("ads_bucket", observed=True)["converted"].agg(
        users="count", conversions="sum", conversion_rate="mean"
    )
    print("\nConversion by ads seen (ad group only):")
    print(exposure)

    # --- 5. Break-even sensitivity ----------------------------------------
    # No revenue/cost columns exist, so money values are explicit assumptions.
    print(f"\nPer 1,000 users, ads bring ~{lift * 1000:.1f} extra conversions.")
    for value in [10, 20, 50, 100]:
        print(f"  Value/conversion {value:>3}: "
              f"break-even ad budget per 1,000 users = {lift * 1000 * value:.1f}")

    # --- 6. Figures ---------------------------------------------------------
    figures = BASE / "figures"
    figures.mkdir(exist_ok=True)

    fig, ax = plt.subplots(figsize=(6, 4))
    rates = [p2 * 100, p1 * 100]
    ax.bar(["PSA (control)", "Ad"], rates, color=["#9db2ce", "#2f6f4e"])
    for i, rate in enumerate(rates):
        ax.text(i, rate + 0.05, f"{rate:.2f}%", ha="center")
    ax.set_ylabel("Conversion rate (%)")
    ax.set_title("Conversion rate: ad vs PSA")
    ax.set_ylim(0, max(rates) * 1.2)
    fig.tight_layout()
    fig.savefig(figures / "conversion_by_group.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(exposure.index.astype(str), exposure["conversion_rate"] * 100,
           color="#2f6f4e")
    ax.set_xlabel("Ads seen (ad group only)")
    ax.set_ylabel("Conversion rate (%)")
    ax.set_title("Conversion rate rises with ad exposure (observational)")
    fig.tight_layout()
    fig.savefig(figures / "conversion_by_exposure.png", dpi=200)
    plt.close(fig)

    print(f"\nFigures saved to {figures}")


if __name__ == "__main__":
    main()
