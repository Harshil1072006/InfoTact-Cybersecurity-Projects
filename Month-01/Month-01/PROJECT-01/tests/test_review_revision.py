import json
from pathlib import Path
from unittest.mock import patch

import pytest

from src.research_feeds import parse_text, parse_threatfox, build_review_report


def test_dashboard_is_valid_ndjson_and_all_references_resolve():
    p = Path(__file__).resolve().parents[1] / "kibana/dashboard_export.ndjson"
    docs = [json.loads(line) for line in p.read_text().splitlines() if line.strip()]
    keys = {(d["type"], d["id"]) for d in docs}
    assert len(docs) == len(keys) == 9
    assert sum(d["type"] == "visualization" for d in docs) == 7
    assert sum(d["type"] == "dashboard" for d in docs) == 1
    for d in docs:
        assert all((r["type"], r["id"]) in keys for r in d.get("references", []))


def test_plain_feed_rejects_wrong_types():
    rows, invalid = parse_text("192.0.2.1\nexample.invalid\n#comment", "BlocklistDE", "ip")
    assert len(rows) == invalid == 1
    assert rows[0]["disposition"] == "review_only"


def test_threatfox_normalizes_and_retains_port():
    rows, invalid = parse_threatfox({"query_status": "ok", "data": [
        {"ioc_type": "ip:port", "ioc": "192.0.2.1:80"},
        {"ioc_type": "domain", "ioc": "EXAMPLE.INVALID"},
        {"ioc_type": "ip:port", "ioc": "192.0.2.1:99999"},
        {"ioc_type": "ip:port", "ioc": "[2001:db8::5]:443"},
    ]})
    assert invalid == 1
    assert rows[0]["port"] == 80
    assert rows[1]["indicator"] == "example.invalid"
    assert rows[2]["indicator"] == "2001:db8::5"
    assert all(r["disposition"] == "review_only" for r in rows)


def test_threatfox_rejects_invalid_response():
    with pytest.raises(ValueError):
        parse_threatfox({"query_status": "auth_error"})


def test_fixture_report_uses_no_network_and_counts_duplicates():
    with patch("src.research_feeds.requests.get", side_effect=AssertionError("network")), \
         patch("src.research_feeds.requests.post", side_effect=AssertionError("network")):
        report = build_review_report()
    assert report["mode"] == "synthetic_offline"
    assert report["valid_records"] == 5
    assert report["unique_records"] == 4
    assert report["duplicates"] == 1
    assert report["database_writes"] == report["firewall_changes"] == 0
    assert report["metric_unit"] == "feed_indicators_not_soc_events"


def test_live_missing_key_is_explicit_and_no_post():
    with patch.dict("os.environ", {"THREATFOX_AUTH_KEY": ""}), \
         patch("src.research_feeds._get_text", return_value=""), \
         patch("src.research_feeds.requests.post", side_effect=AssertionError("network")):
        report = build_review_report(live=True)
    assert report["source_results"]["ThreatFox"]["status"] == "skipped_missing_key"
