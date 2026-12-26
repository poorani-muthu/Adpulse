# AdPulse | Which users should receive an ad?
[![View Dashboard](https://img.shields.io/badge/View_Dashboard-00796B?style=for-the-badge&logo=github&logoColor=white)](https://poorani-muthu.github.io/Adpulse/)

[Setup and verification](AdPulse-Guide.pdf) · [SQL](analytics/sql/) · [Power BI source](analytics/powerbi/AdPulse.pbip) · [Data and methods](METHODS.md)

**Recommendation — test the simpler response rule first.** At 20% reach, a response ranking and an uplift ranking selected the same audience on this benchmark. Both estimated 40.45 additional conversions per 10,000 targeted users versus 10.13 for uniform selection. At this reach the more complex ranking added no measurable targeting advantage.

## A quick tour

1. **Overview and Incrementality.** Compare 0.309% conversion for assigned treatment with 0.194% for control. The unadjusted difference was 11.52 basis points, with an approximate 95% interval of 10.85–12.19 bp.
2. **Audience and Visit funnel.** Compare training and test results for ten anonymous bands. Keep all assigned users in the primary comparison. Exposure and visits occur after assignment.
3. **Targeting.** Change reach from 20% to 80% and then 100%. The two rankings diverge slightly at 80% and coincide with uniform selection at full reach.
4. **Budget.** Vary cost, margin and reach. The INR amounts are hypothetical unit economics. This dataset has no media prices, campaign budgets or order values.
5. **Pilot design.** Size a fresh eligibility test. Comparing policy A against policy B requires a separate policy-level design.

## Run locally

Extract everything, then open docs/index.html or run START_WINDOWS.cmd with Python 3.11+. No account, API key, pip install or server is needed for the core study. Run `python analytics/run.py` to regenerate the SQLite database, CSVs, embedded Power Query rows and standalone HTML. Close Power BI first. The [DAX reference](analytics/powerbi/measures.dax) contains 45 measures already present in the model.

The React landing page uses the same report without login. The original campaign application remains a separate engineering demo behind /login. Its illustrative optimiser now compares equal budgets over identical eligible campaigns. Historical demo values and fraud examples do not feed the experiment. Use only the standalone docs folder for the public analytics site. The old server demo needs separate credential and deployment review.

## Scope and credit

The input is a frequency table derived from all 13,979,592 rows in the Criteo uplift v2.1 release. Criteo's non-uniform subsampling prevents inference of original campaign lift. This is an offline benchmark, not a production performance claim.

Criteo AI Lab · Diemert, Betlei, Renaudin and Amini (2018), [A Large Scale Benchmark for Uplift Modeling](https://openreview.net/pdf?id=Q83-QeTB9lS). [Dataset](https://huggingface.co/datasets/criteo/criteo-uplift) and adapted tables and reports under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). See METHODS.md for changes, attribution and limitations.
