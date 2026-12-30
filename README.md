# Marketing A/B Test Analysis: Do Ads Drive Incremental Conversions?

An end-to-end A/B test analysis using the Kaggle
[Marketing A/B Testing](https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing)
dataset (CC0). Most users saw an advertisement (`ad` group); a small holdout
group saw a public service announcement instead (`psa` group). The question:
did the ads actually cause extra purchases, and would the lift be worth
paying for?

## Key findings

| Group | Users | Conversions | Conversion rate |
|---|---:|---:|---:|
| Ad | 564,577 | 14,423 | **2.55%** |
| PSA (control) | 23,524 | 420 | **1.79%** |

- **Lift: +0.77 percentage points** (about **+43%** relative), or roughly
  **77 extra conversions per 10,000 users**.
- The difference is highly statistically significant: two-proportion z-test
  **z = 7.37, p ≈ 1.7 × 10⁻¹³**, with a 95% confidence interval for the lift
  of **0.60 to 0.94 percentage points**. Under the assumption that users were
  randomly assigned, a gap this large is essentially impossible to explain
  by luck alone.
- Data quality was clean: 588,101 users, no missing values, no duplicated
  user IDs.

![Conversion rate by group](figures/conversion_by_group.png)

## Ad exposure: strong association, not proof of causation

Within the ad group, conversion rises steeply with the number of ads seen,
from 0.16% (1 ad) to 17.14% (100+ ads).

![Conversion rate by ad exposure](figures/conversion_by_exposure.png)

This must **not** be read as "show everyone 100+ ads and conversion will hit
17%". Ad exposure was not randomly assigned: users who saw more ads were
likely more active or higher-intent to begin with, and ad systems often
retarget users who already showed interest. The ad-vs-PSA comparison
supports a causal claim (given random assignment); the exposure breakdown
only shows association.

## Would the lift pay for itself? Break-even analysis

The dataset has no revenue or ad-cost columns, so ROI cannot be computed
directly. Instead, a break-even sensitivity analysis asks how much could be
spent on ads per 1,000 users before the campaign stops paying off, under
explicit assumptions about the value of one conversion:

| Assumed value per conversion | Break-even ad budget per 1,000 users |
|---:|---:|
| 10 | 76.9 |
| 20 | 153.8 |
| 50 | 384.6 |
| 100 | 769.2 |

For example, if a conversion is worth 50, the campaign breaks even at an ad
cost of about 385 per 1,000 users; spending 500 would lose money despite the
significant lift. Statistical significance alone does not guarantee profit.

## Limitations

- The dataset does not fully document how users were assigned to groups, and
  the split is unbalanced (96% ad / 4% PSA). Results assume random assignment.
- No revenue, order value, or ad-cost data, so business impact is estimated
  through stated assumptions rather than measured.
- Ad exposure (`total_ads`) is observational and confounded by user intent
  and targeting, so no causal claim is made from it.

## How to run

1. Download `marketing_AB.csv` from
   [Kaggle](https://www.kaggle.com/datasets/faviovaz/marketing-ab-testing)
   and place it in the `data/` folder.
2. Install dependencies and run the analysis:

```bash
pip install -r requirements.txt
python analysis.py
```

The script prints data-quality checks, group conversion rates, the z-test
and confidence interval, the exposure breakdown, and the break-even table,
and regenerates the figures in `figures/`.

## Tools

Python, pandas, SciPy (normal distribution for the z-test), matplotlib.
