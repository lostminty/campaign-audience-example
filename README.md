# Campaign Audience Selection — Portfolio Example

**Ben Cartner** · Prepared December 2026 to show Michelle Mackie (Enrich+), ahead of 23 December.

## Why this example

Michelle shared the SPCA **Campaign Data Specialist** role (remote, 14-month fixed term): data briefs, campaign audiences, queries against a campaign/fundraising database, imports/exports, testing and troubleshooting, Excel — Raiser's Edge desirable.

I don't have Raiser's Edge experience, so this example demonstrates the underlying work on open data: taking a supporter database, checking its quality, turning a campaign brief into explicit selection rules, and producing a clean audience file an external supplier could use.

## Data

Kaggle: [Animal Charity — Wildlife Conservation Donations](https://www.kaggle.com/datasets/jaderz/synthetic-animal-charity-donations) — 10,000 synthetic donation records for a fictional animal charity (donor demographics, gift type/amount/date, payment method, newsletter opt-in, referral channel, campaign). Synthetic data, no real supporters — a safe stand-in for a CRM extract.

## What I did

1. **Data-quality checks first** (`data_quality_summary.csv`): 10,000 rows, all donor IDs unique, 1 duplicate email, no missing values, no invalid emails, no non-positive gifts, gifts spanning Jun 2023–Jun 2025, 49.9% newsletter opt-in. In a real CRM I'd expect messier results — duplicates, deceased/do-not-contact flags, address hygiene — and the checks are where that surfaces.
2. **Turned a brief into rules.** Brief: email appeal to warm supporters. Rules: opted in to email + gave within the last 18 months + one-time givers only (monthly givers get a different journey) + exclude lapsed low-value single gifts.
3. **Implemented it twice**: in Python/pandas (`campaign_audience.py`) and as the equivalent SQL query against the database — the form it would take in a CRM. Both selections agree (2,203 rows).
4. **Produced the supplier file** (`campaign_audience.csv`): one row per supporter (deduped on email, most recent gift kept) with contact, country, last campaign, last gift amount and date.

## Result

- **2,203 supporters** selected from 10,000 records.
- Spread across all seven past campaigns (284–339 each) — no single campaign dominates, so creative can be generic or lightly personalised by last campaign.
- Median last gift in the audience: **$23.53**.
- Top countries: USA, UK, France, Germany, Canada (NZ: in the full data, 508 records).

## What I'd do next with real data

- Suppression files: unsubscribes, bounces, deceased, do-not-contact, recent complainers.
- RFM segmentation (recency/frequency/value) instead of a single cut, and a holdout group to measure uplift.
- Test sends and seed addresses before the full send; post-campaign import of responses back into the CRM with matching rules and exception reporting.

## Stack

Python · pandas · SQL · Excel-ready CSV outputs. Reproducible: `python3 campaign_audience.py`.
