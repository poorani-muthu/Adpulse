# Experiment definitions and reproducibility

## Source

[Criteo AI Lab](https://huggingface.co/datasets/criteo/criteo-uplift), revision 2424920019e49d52d72c13ac1143ec5d53af276b, criteo-research-uplift-v2.1.csv.gz. Eustache Diemert, Artem Betlei, Christophe Renaudin and Massih-Reza Amini, [A Large Scale Benchmark for Uplift Modeling](https://openreview.net/pdf?id=Q83-QeTB9lS), AdKDD 2018. The data and adapted extracts and reports are shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Retain credit, changes, noncommercial restriction and share-alike terms. No endorsement is implied.

Published gzip SHA-256 observed in this build
`2716e1bf0fd157a93b5bf86924d9088419dfbac2022c6cd90030220634f616dc`

For an optional full rebuild download [the gzip](https://huggingface.co/datasets/criteo/criteo-uplift/resolve/main/criteo-research-uplift-v2.1.csv.gz) and keep it compressed. In a fresh copy of the package use Python 3.11 with pandas and numpy. From the project root run the following.

```powershell
py -3.11 -m pip install pandas numpy
py -3.11 analytics/prepare.py "$HOME\Downloads\criteo-research-uplift-v2.1.csv.gz"
py -3.11 analytics/run.py
```

The original file has 12 anonymous features and four flags. This project discards unused features and aggregates split, band and the four flags with an exact frequency count. Summing users reconstructs all observations. Raw rows are unnecessary for the packaged analyses. No missing rows were imputed.

## Design

NumPy default_rng(2026) assigns draws below 0.6 to training in source order. The other 5,591,716 rows are used for evaluation. Fixed feature boundaries were chosen after inspecting the initial feature distributions only. f0 splits at 16.4, 22.4, 23.9 and 25.7. Within each band f6 below -3.28 is the odd segment and the upper group is even. S01 therefore means f0 below 16.4 and f6 below -3.28. These arbitrary, projected features are not interpretable as ages, devices or market segments.

For each arm divide outcomes by assigned users. The primary contrast is treatment minus control. Multiply by 10,000 for basis points. Relative lift divides the difference by the control rate. The independent-binomial standard error is sqrt(pT(1-pT)/nT + pC(1-pC)/nC). Intervals use ±1.96 standard errors. All conversions also had a visit in this extract. Conditioning on visits or delivery can create selection bias. Never compare exposed versus unexposed as a randomised effect.

## Targeting

Freeze two rankings on Train using SQL ROW_NUMBER and segment ID to break ties. Response sorts treated conversion rates. Uplift sorts within-band conversion differences. Allocate the specified share of test users in rank order, randomising within the final partial band. Uniform uses the full test population mix. Each policy estimate is the weighted mean of within-band test differences per 10,000 targeted users. The uniform estimate (10.13 bp) standardises both arms to common segment weights. The pooled Test contrast (11.48 bp) uses each arm's actual mix. They need not match.

For a fixed policy take the square root of the sum of within-band variances multiplied by squared weights. For a comparison against uniform, use squared differences between weights because both estimates use the same observations. Intervals condition on selected ranks and population mix. They ignore pooled trial clustering, data privacy sampling, feature choice and multiple testing. Use for exploration. The published rows cannot establish advertiser-specific returns.

## Decision rules

Cost per assigned user and contribution per additional conversion are assumptions. Net = targeted users × (gain per 10,000 × contribution / 10,000 − cost). HTML compares five reach levels plus spending nothing. Power BI compares the five positive levels with contribution fixed at INR 1,000. Compare the best net against zero. Reach is target eligibility, not guaranteed impression delivery. Break-even cost equals gain × contribution / 10,000.

A new trial should use a current control baseline. Sample size per arm is ceil(((1.96 sqrt(2m(1−m)) + 0.84162 sqrt(p(1−p)+q(1−q))) / (q−p))²), where m=(p+q)/2 and q=p+MDE. This is a two-sided 5% test with 80% power, no attrition and independent users. Predefine one conversion per user, a fixed window, sample ratio checks and contribution guardrails. The planned 6 bp effect is an assumption, not an observed pilot result.

## File map

- analytics/sql/01_experiment.sql builds assignment counts, band scores and outcome totals.
- analytics/sql/02_policy.sql matches fixed training ranks with held-out groups.
- analytics/run.py computes intervals, policy weights, 75 scenarios and pilot requirements.
- analytics/outputs holds the six report data tables. Overview and Visit funnel share Arms.
- analytics/powerbi contains the project and DAX reference. Footers are fixed reference values.
- docs/index.html and frontend/public/criteo.html are generated from analytics/web.template.
