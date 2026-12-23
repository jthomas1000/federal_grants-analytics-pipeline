"""Checks what the loader sends to Postgres, using a stand-in engine."""
from contextlib import contextmanager

import pandas as pd

from load import load_to_postgres


def test_missing_currency_is_sent_as_none(monkeypatch):
    sent = []

    class FakeConnection:
        def execute(self, _sql, records):
            sent.extend(records)

    class FakeEngine:
        @contextmanager
        def begin(self):
            yield FakeConnection()

    monkeypatch.setattr(load_to_postgres, "create_engine", lambda _url: FakeEngine())
    df = pd.DataFrame({
        "metric_date": pd.to_datetime(["2026-08-01", "2026-08-01"]),
        "source": "s", "channel": "c", "metric_name": ["revenue", "sessions"],
        "metric_value": [1.0, 2.0], "currency": ["USD", float("nan")],
    })
    assert load_to_postgres.load_unified_metrics(df) == 2
    assert [r["currency"] for r in sent] == ["USD", None]
