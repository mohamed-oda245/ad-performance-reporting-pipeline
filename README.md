# Ad Performance Reporting Pipeline

[![CI](https://github.com/mohamed-oda245/ad-performance-reporting-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/mohamed-oda245/ad-performance-reporting-pipeline/actions/workflows/ci.yml)

Turns daily Meta, Google and TikTok exports into the numbers a client asks about: spend, CTR, CPA and ROAS per channel, what moved week over week, and what broke. One self-contained HTML report at the end.

1. **Checks Before It Counts** → schema, negative values, clicks above impressions and duplicate rows are caught, and bad input fails loudly instead of producing a number that looks fine.
2. **Ratios From Sums** → CTR, CPC, CPA and ROAS come from summed numerators and denominators, never from averaging per-row ratios.
3. **Names What Broke** → a rolling median and MAD over the previous 14 days flags the day a channel moved, with the date and the channel attached.
4. **One File to Send** → the charts and tables inline into a single HTML report with no server and no dashboard login.

## What the tests show

- **7 tests** with `pytest -q`, one of which checks the SQL KPI results against pandas.
- **3 of 3 injected faults found, 0 false alarms**: a budget runaway, a campaign paused by mistake and a delivery drop, all planted in the seeded generator. `tests/test_claims.py` asserts exactly that sentence on every push, so if the detector is retuned the README has to be updated with the new numbers rather than going quietly stale.
- **The limit:** every row is synthetic. No real ad account, client or result is shown.

GitHub Actions runs `pytest -q` and then a full pipeline run into `out/` on every push.

> **All data in this repo is synthetic.** It is produced by a seeded generator (`src/adreport/synth.py`) with three deliberately injected faults. No real ad accounts, clients or results are shown. To use it on your own export, pass `--csv` (columns listed below).

![Generated report](docs/report.png)

## What it shows

- **Validation:** schema, negative values, clicks above impressions, duplicate rows. Bad input fails loudly.
- **SQL KPIs in DuckDB** (`sql/`): CTR, CPC, CPA, ROAS from summed numerators and denominators, not averages of ratios. Tests check the SQL results against pandas.
- **Anomaly detection:** rolling median and MAD over the previous 14 days with a Poisson-noise floor. On the synthetic data it finds all 3 injected faults (budget runaway, campaign paused by mistake, delivery drop) and flags nothing else.
- **Report:** matplotlib charts and Jinja2 template into one self-contained `report.html`.

## Run it

```bash
git clone https://github.com/mohamed-oda245/ad-performance-reporting-pipeline
cd ad-performance-reporting-pipeline
pip install -e ".[dev]"
python -m adreport --out out      # synthetic data -> out/report.html, channel_kpis.csv, anomalies.csv
pytest -q                          # 7 tests
python -m adreport --csv my_export.csv --out out
```

Input CSV columns: `date, channel, campaign, spend, impressions, clicks, conversions, revenue` (one row per campaign per day).

## Layout

```
src/adreport/   synth.py  store.py  anomaly.py  report.py  cli.py
sql/            channel_kpis.sql  weekly_trend.sql  campaign_daily.sql
tests/          test_pipeline.py  test_claims.py
```

## Limits

- Single-day anomaly checks on low-volume conversion counts (about 5 a day) are too noisy to be useful, so the detector watches spend, clicks and conversions with count-aware thresholds and will miss a one-day conversion dip on a small campaign.
- The first and last weeks in the charts are partial weeks.
- This is a pipeline sample, not a Power BI file. The same KPI definitions can feed a Power BI model.

## License

MIT
