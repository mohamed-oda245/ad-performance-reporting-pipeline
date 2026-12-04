import pandas as pd
import pytest

from adreport import anomaly, cli, store, synth


@pytest.fixture(scope="module")
def df():
    return synth.generate()


def test_generation_is_deterministic():
    pd.testing.assert_frame_equal(synth.generate(seed=1, days=20), synth.generate(seed=1, days=20))


def test_validate_rejects_bad_data(df):
    bad = df.copy()
    bad.loc[0, "clicks"] = bad.loc[0, "impressions"] + 1
    with pytest.raises(store.ValidationError):
        store.validate(bad)
    with pytest.raises(store.ValidationError):
        store.validate(df.drop(columns=["revenue"]))
    with pytest.raises(store.ValidationError):
        store.validate(pd.concat([df, df.head(1)]))


def test_kpis_match_pandas(df):
    con = store.connect(df)
    k = store.query(con, "channel_kpis").set_index("channel")
    for ch, g in df.groupby("channel"):
        assert k.loc[ch, "roas"] == pytest.approx(g.revenue.sum() / g.spend.sum())
        assert k.loc[ch, "ctr"] == pytest.approx(g.clicks.sum() / g.impressions.sum())
        assert k.loc[ch, "cpa"] == pytest.approx(g.spend.sum() / g.conversions.sum())


def test_detector_finds_every_injected_anomaly(df):
    daily = store.query(store.connect(df), "campaign_daily")
    flagged = anomaly.detect(daily)
    found = {(r.campaign, pd.Timestamp(r.date).date().isoformat()) for r in flagged.itertuples()}
    for target in synth.injected_anomalies():
        assert target in found


def test_detector_has_few_false_alarms(df):
    daily = store.query(store.connect(df), "campaign_daily")
    flagged = anomaly.detect(daily)
    injected = set(synth.injected_anomalies())
    false = [r for r in flagged.itertuples() if (r.campaign, pd.Timestamp(r.date).date().isoformat()) not in injected]
    assert len(false) <= 5  # out of 1,080 campaign-days x 3 metrics


def test_cli_end_to_end(tmp_path):
    result = cli.run(None, str(tmp_path))
    assert result["rows"] == 9 * 120
    html = (tmp_path / "report.html").read_text()
    assert "Synthetic data" in html and "<img" in html
    assert (tmp_path / "anomalies.csv").exists()
