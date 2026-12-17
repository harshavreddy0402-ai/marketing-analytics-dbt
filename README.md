# Marketing campaign analytics with dbt

## Break-even analysis

Open [Break-even analysis](http://127.0.0.1:8766/?page=analysis) after starting the portal below.
Illustrative 40% gross margin before media spend. Contribution excludes overhead and does not measure incrementality. The chart summarizes the snapshot; filters narrow the table and CSV export.
Run `python3 -m unittest test_decisions test_key_audit` for regression checks.

## Investigate record quality

Run `python3 portal.py` and open [Key audit](http://127.0.0.1:8766/?page=audit).
The audit checks **day + campaign_id** in the campaigns snapshot, not the entire upstream history.
Open **Replay lab** to compare a retry, a conflicting update and an incomplete key without changing source data.
Run `python3 -m unittest test_key_audit` to verify the rules.

```mermaid
flowchart LR
    A[campaigns snapshot] --> B{Complete key?}
    B -->|No| C[Missing key]
    B -->|Yes| D{Seen before?}
    D -->|No| E[Keep reference]
    D -->|Yes| F[Compare fields]
    F --> G[Replay or conflict]
```

## Interactive analytics application

Launch the full multi-page workspace with `python3 portal.py`, then open http://127.0.0.1:8766. See [PORTAL.md](PORTAL.md) for setup, data sources, and controls.

Independent AI-assisted portfolio project using synthetic spend and attributed purchase data. The goal is trusted channel KPIs without fanout from joining campaign-day spend to individual conversions.

```mermaid
flowchart LR
 A[Spend CSV seed] --> S[Staging spend]
 B[Conversion CSV seed] --> T[Staging conversions]
 S --> F[Campaign-day fact]
 T --> C[Preaggregate conversions] --> F
 F --> G[Channel mart]
 G --> H[CSV and HTML dashboard]
```
## Local demo
```bash
python local_demo.py
python -m unittest -v
```
Open dashboard.html in a browser or import channel_report.csv into Power BI/Tableau. Standard-library SQLite executes the SQL models after resolving ref() calls. It is a reference runner, not dbt itself. Tests check aggregate totals, zero-conversion ratios and intentional failing input.

## Snowflake / dbt
Install requirements-snowflake.txt in a virtual environment. Configure Snowflake credentials via environment variables and copy profiles.example.yml into your dbt profile directory as profiles.yml (never commit credentials). Use an authorized warehouse and schema, then execute `dbt build`. Seeds, staging views, materialized marts and SQL/generic tests are provided. Live Snowflake and dbt execution were not available in the development environment; the SQLite runner verifies the portable SQL and singular tests locally.

## KPI definitions
CTR = clicks / impressions; conversion rate = conversions / clicks; CPA = USD spend / conversions; ROAS = attributed revenue / spend. Denominators of zero return NULL. Conversions are pre-aggregated at campaign-day grain before joining to spend, preserving spend. Search totals $2,000 spend, 3 conversions and $3,250 attributed revenue. Display records zero conversions and undefined CPA. No causal lift, customer identity resolution or real ad platform integration is claimed.

## Further improvements
Use actual CRM/CDP exports with consent, source freshness, late attribution policies, currency conversion, slowly changing campaign dimensions and governed metric definitions. Add incremental models and an approved dbt CI environment. This project is a demonstration, not past employment.
