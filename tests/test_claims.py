"""The two numbers the README states about the detector, checked as stated.

The README says: "3 of 3 injected faults found and nothing else". The existing
suite checks that every injected fault is found and tolerates up to 5 false
alarms, which is a weaker statement than the README makes. This checks the
sentence the README actually prints, so the prose and the run cannot drift.

The generator is seeded, so these numbers are stable. If the detector is
retuned, this fails and the README has to be updated with the new numbers
instead of quietly going stale.

Run from the repository root:  python -m pytest -q tests/test_claims.py
"""
import pandas as pd

from adreport import anomaly, store, synth


def test_every_injected_fault_is_found_and_nothing_else_is():
    df = synth.generate()
    daily = store.query(store.connect(df), "campaign_daily")
    flagged = anomaly.detect(daily)

    injected = set(synth.injected_anomalies())
    found = {(r.campaign, pd.Timestamp(r.date).date().isoformat()) for r in flagged.itertuples()}

    # 1. All three injected faults are found.
    assert len(injected) == 3, f"the generator injects {len(injected)} faults, the README says 3"
    assert injected <= found, f"missed: {sorted(injected - found)}"

    # 2. And nothing else: no flagged row is outside the injected set.
    false_alarms = sorted(found - injected)
    assert false_alarms == [], f"{len(false_alarms)} false alarm(s): {false_alarms}"

    # 3. One flag per injected fault, not several for the same one.
    assert len(flagged) == len(injected), (
        f"{len(flagged)} rows flagged for {len(injected)} injected faults"
    )
