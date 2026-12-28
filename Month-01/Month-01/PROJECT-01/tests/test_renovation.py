"""Regression coverage for the local-safe renovation."""

from datetime import datetime, timezone
import json
from unittest.mock import MagicMock, patch

import pytest

from src.models import Indicator
from src.fetch_feeds import parse_plain_iocs
from src.db import insert_indicators
from src.offline_demo import build_demo_report
from src import enforcer, rollback_api


@pytest.mark.parametrize("value, kind", [
    ("not an ip", "ip"),
    ("01.2.3.4", "ip"),
    ("192.0.2.1\n", "domain"),
    ("wrong", "hash"),
    ("a" * 33, "hash"),
    ("example..invalid", "domain"),
    ("https://", "url"),
    ("ftp://example.invalid", "url"),
    ("https://user:password@example.invalid", "url"),
    ("   ", "ip"),
])
def test_malformed_indicator_rejected(value, kind):
    with pytest.raises(ValueError):
        Indicator(indicator=value, type=kind, source="Synthetic")


def test_utc_and_canonical_indicators():
    model = Indicator(indicator=" EXAMPLE.INVALID. ", type="domain", source=" Synthetic ",
                      observed_at="2026-05-12T01:02:03")
    assert model.indicator == "example.invalid"
    assert model.source == "Synthetic"
    assert model.observed_at == datetime(2026, 5, 12, 1, 2, 3, tzinfo=timezone.utc)
    model.calculate_risk()
    assert 0 <= model.risk_score <= 100


def test_duplicate_case_insensitive_tags_do_not_inflate_score():
    model = Indicator(indicator="192.0.2.1", type="ip", source="Synthetic",
                      confidence=20, tags=["malware", " MALWARE ", "Malware"])
    model.calculate_risk()
    assert model.risk_score == 50


def test_feed_drops_invalid_and_normalizes():
    rows = parse_plain_iocs("# comment\ninvalid value\n192.0.2.4\nEXAMPLE.INVALID.\n", "Synthetic")
    assert [(row["indicator"], row["type"]) for row in rows] == [
        ("192.0.2.4", "ip"), ("example.invalid", "domain")]


def test_demo_is_deterministic_and_offline():
    with patch("socket.socket", side_effect=AssertionError("socket called")), patch("subprocess.run", side_effect=AssertionError("command called")):
        report = build_demo_report()
    assert report == build_demo_report()
    assert report["mode"] == "synthetic-offline"
    assert report["raw_count"] == 6
    assert report["validated_count"] == 5
    assert report["rejected_count"] == 1
    assert report["review_count"] == 1


def test_real_mongomock_upsert(mock_collection):
    row = {"indicator": "192.0.2.1", "type": "ip", "source": "synthetic",
           "observed_at": datetime(2026, 1, 1, tzinfo=timezone.utc), "confidence": 40}
    with patch("src.db.get_collection", return_value=mock_collection):
        assert insert_indicators([row]) == 1
        row["confidence"] = 70
        row["observed_at"] = datetime(2026, 1, 2, tzinfo=timezone.utc)
        assert insert_indicators([row]) == 0
    record = mock_collection.find_one({"indicator": row["indicator"]})
    assert record["confidence"] == 70
    assert record["first_seen"].day == 1
    assert record["last_seen"].day == 2


def test_enforcer_respects_threshold_and_filters_invalid(monkeypatch):
    records = [
        {"indicator": "invalid", "risk_score": 99, "source": "Synthetic", "tags": []},
        {"indicator": "192.0.2.3", "risk_score": 90, "source": "Synthetic", "tags": []},
        {"indicator": "192.0.2.4", "risk_score": 99, "source": "Synthetic", "tags": []},
    ]
    query = MagicMock(return_value=records)
    action = MagicMock(return_value=True)
    monkeypatch.setattr(enforcer, "query_high_risk_ips", query)
    monkeypatch.setattr(enforcer, "add_firewall_block", action)
    state = {"blocked": {}}
    assert enforcer.run_enforcement_cycle(MagicMock(), state, dry_run=True, threshold=95) == (1, 0)
    assert query.call_args.args[1] == 95
    action.assert_called_once_with("192.0.2.4", dry_run=True)


@pytest.fixture()
def api(tmp_path, monkeypatch):
    state = tmp_path / "demo.json"
    state.write_text(json.dumps({"blocked": {"192.0.2.4": {"risk_score": 99}}}))
    monkeypatch.setattr(rollback_api, "_DRY_RUN", True)
    monkeypatch.setattr(rollback_api, "ROLLBACK_API_KEY", "")
    monkeypatch.setattr(rollback_api, "STATE_FILE", state)
    monkeypatch.setattr(rollback_api, "ROLLBACK_LOG", tmp_path / "rollback.jsonl")
    monkeypatch.setattr(rollback_api, "LOG_FILE", tmp_path / "enforcer.log")
    return rollback_api.app.test_client(), state


@pytest.mark.parametrize("body", [{"confirm": "true"}, {"confirm": 1}, ["true"], None])
def test_rollback_all_requires_literal_boolean(api, body):
    client, state = api
    assert client.post("/api/rollback-all", json=body).status_code == 400
    assert "192.0.2.4" in json.loads(state.read_text())["blocked"]


@pytest.mark.parametrize("body", [["invalid"], {"reason": ["invalid"]}, {"analyst": "one\ntwo"}])
def test_bad_rollback_body_rejected(api, body):
    client, state = api
    assert client.post("/api/rollback/192.0.2.4", json=body).status_code == 400
    assert "192.0.2.4" in json.loads(state.read_text())["blocked"]


@pytest.mark.parametrize("limit", ["bad", "-1", "0", "1001"])
def test_bad_audit_limit_rejected(api, limit):
    client, _state = api
    assert client.get("/api/audit?limit=" + limit).status_code == 400


def test_actual_rollback_requires_authentication(api, monkeypatch):
    client, state = api
    monkeypatch.setattr(rollback_api, "_DRY_RUN", False)
    with patch("src.rollback_api._remove_firewall_rule", side_effect=AssertionError("live call")):
        assert client.post("/api/rollback/192.0.2.4", json={}).status_code == 503
    assert "192.0.2.4" in json.loads(state.read_text())["blocked"]


def test_browser_origin_not_implicitly_trusted(api):
    client, _state = api
    response = client.get("/api/blocked", headers={"Origin": "https://example.invalid"})
    assert "Access-Control-Allow-Origin" not in response.headers


def test_demo_paths_differ_from_live():
    assert enforcer.STATE_FILE.name == "enforcer_demo_state.json"
    assert rollback_api.STATE_FILE.name == "enforcer_demo_state.json"
    assert rollback_api.ROLLBACK_LOG.name == "rollback_demo.log"


def test_demo_loader_only_writes_demo_index(monkeypatch):
    from load_demo_data import bulk_load, INDEX_NAME, ensure_index
    assert INDEX_NAME == "demo-indicators"
    client = MagicMock()
    ensure_index(client)
    client.indices.delete.assert_not_called()
    with patch("elasticsearch.helpers.bulk") as bulk:
        def verify(_client, actions, **kwargs):
            action = list(actions)[0]
            assert action["_index"] == "demo-indicators"
            assert action["_source"]["dataset_kind"] == "synthetic-demo"
            return 1, []
        bulk.side_effect = verify
        assert bulk_load(client, [{"indicator": "192.0.2.1", "source": "Synthetic"}]) == (1, [])


def test_manual_preview_does_not_connect(monkeypatch, capsys):
    import add_ip
    monkeypatch.setattr("sys.argv", ["add_ip.py", "192.0.2.12", "--preview"])
    with patch("socket.socket", side_effect=AssertionError("socket called")), patch("subprocess.run", side_effect=AssertionError("command called")):
        add_ip.main()
    result = json.loads(capsys.readouterr().out)
    assert result["indicator"] == "192.0.2.12"
    assert result["confidence"] == 50


def test_csv_preview_accepts_sparse_rows_and_rejects_invalid(tmp_path, monkeypatch, capsys):
    import import_csv
    sample = tmp_path / "sample.csv"
    sample.write_text("indicator,type,source,tags\n192.0.2.7,ip\nnot-an-ip,ip\n")
    monkeypatch.setattr("sys.argv", ["import_csv.py", str(sample), "--preview"])
    with patch("socket.socket", side_effect=AssertionError("socket called")):
        import_csv.main()
    assert "Validated 1 record(s); no data stored." in capsys.readouterr().out
