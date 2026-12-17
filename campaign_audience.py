"""Campaign audience selection example.

Simulates the core work of a Campaign Data Specialist: take a supporter
database, run data-quality checks, apply a campaign brief as explicit
selection rules (mirrored in SQL), and produce a supplier-ready audience
file plus a QA summary.

Data: Kaggle "Animal Charity: Wildlife Conservation Donations"
(synthetic, 10,000 donation records) — a stand-in for a fundraising CRM
extract such as Raiser's Edge. No real supporter data.
"""
import sqlite3
import pandas as pd

RAW = "data/animal_charity_donation_records.csv"

df = pd.read_csv(RAW, parse_dates=["donation_date"])

# --- 1. Data-quality checks (what I'd run on any CRM extract) ---
qa = {
    "rows": len(df),
    "unique_donor_ids": df.donor_id.nunique(),
    "duplicate_donor_ids": int(df.duplicated("donor_id").sum()),
    "duplicate_emails": int(df.duplicated("email").sum()),
    "missing_values": int(df.isna().sum().sum()),
    "invalid_emails": int((~df.email.str.contains(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")).sum()),
    "non_positive_amounts": int((df.donation_amount <= 0).sum()),
    "date_range": f"{df.donation_date.min().date()} to {df.donation_date.max().date()}",
    "newsletter_opt_in_rate": round(float(df.newsletter_opt_in.mean()), 3),
}

# --- 2. Campaign brief, as selection rules ---
# Brief: email appeal to warm supporters. Include donors who opted in to
# email, gave in the last 18 months of the data, and are not already
# monthly givers (they get a different journey). Exclude anyone whose
# only giving was a single small gift >12 months ago (lapsed, low value).
cutoff = df.donation_date.max() - pd.DateOffset(months=18)
lapsed_cutoff = df.donation_date.max() - pd.DateOffset(months=12)

audience = df[
    (df.newsletter_opt_in)
    & (df.donation_date >= cutoff)
    & (df.donation_type == "One-time")
    & ~((df.donation_date < lapsed_cutoff) & (df.donation_amount < 20))
].copy()

# One row per supporter for the supplier file (most recent gift kept)
audience = audience.sort_values("donation_date").drop_duplicates("email", keep="last")

# --- 3. Same brief in SQL (how it would run against the CRM) ---
con = sqlite3.connect(":memory:")
df.assign(donation_date=df.donation_date.dt.date.astype(str)).to_sql("donations", con, index=False)
sql = f"""
SELECT email, name, country, campaign AS last_campaign,
       donation_amount AS last_gift, donation_date AS last_gift_date
FROM donations
WHERE newsletter_opt_in = 1
  AND donation_date >= date((SELECT MAX(donation_date) FROM donations), '-18 months')
  AND donation_type = 'One-time'
  AND NOT (donation_date < date((SELECT MAX(donation_date) FROM donations), '-12 months')
           AND donation_amount < 20)
"""
sql_rows = pd.read_sql(sql, con)
assert len(sql_rows) >= len(audience)  # SQL is pre-dedupe; pandas file is deduped

# --- 4. Outputs ---
out = audience[["email", "name", "country", "campaign", "donation_amount", "donation_date"]]
out.to_csv("campaign_audience.csv", index=False)

summary = pd.DataFrame([qa]).T.rename(columns={0: "value"})
summary.to_csv("data_quality_summary.csv")

print("QA:", qa)
print(f"Audience (deduped, supplier-ready): {len(out)} supporters")
print(f"SQL selection before dedupe: {len(sql_rows)} rows")
print(out.head().to_string(index=False))
print("\nAudience by last campaign:")
print(out.campaign.value_counts().to_string())
print("\nAudience by country (top 5):")
print(out.country.value_counts().head().to_string())
print(f"\nMedian last gift in audience: ${out.donation_amount.median():.2f}")
