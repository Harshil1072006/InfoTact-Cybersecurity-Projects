"""Opt-in, read-only enrichment preview. Never writes the enforcement index."""
from collections import Counter
from datetime import datetime, timezone
import os
import requests

from .utils import normalize_ioc

COMMUNITY = {
    "OpenPhish": ("https://raw.githubusercontent.com/openphish/public_feed/refs/heads/main/feed.txt", "url"),
    "BlocklistDE": ("https://lists.blocklist.de/lists/all.txt", "ip"),
}
THREATFOX_URL = "https://threatfox-api.abuse.ch/api/v1/"


def parse_text(text: str, source: str, kind: str) -> tuple[list[dict], int]:
    rows, rejected = [], 0
    for line in text.splitlines():
        raw = line.strip()
        if not raw or raw.startswith("#"):
            continue
        try:
            value = normalize_ioc(raw, kind)
        except ValueError:
            rejected += 1
            continue
        rows.append({"indicator": value, "type": kind, "source": source,
                     "disposition": "review_only"})
    return rows, rejected


def parse_threatfox(payload: dict) -> tuple[list[dict], int]:
    if not isinstance(payload, dict):
        raise ValueError("Unexpected ThreatFox response")
    status = payload.get("query_status")
    if status == "no_result":
        return [], 0
    if status != "ok" or not isinstance(payload.get("data"), list):
        raise ValueError("ThreatFox query failed or response is invalid")
    rows, rejected = [], 0
    types = {"domain": "domain", "url": "url", "md5_hash": "hash",
             "sha1_hash": "hash", "sha256_hash": "hash", "ip:port": "ip"}
    for record in payload["data"]:
        if not isinstance(record, dict):
            rejected += 1
            continue
        kind = types.get(record.get("ioc_type"))
        raw = record.get("ioc")
        if not kind or not isinstance(raw, str):
            rejected += 1
            continue
        if record.get("ioc_type") == "ip:port":
            # Record original port separately; do not infer that an entire IP is malicious.
            host, sep, port_text = raw.rpartition(":")
            if not sep or not host or not port_text.isascii() or not port_text.isdecimal() or len(port_text) > 5:
                rejected += 1
                continue
            port = int(port_text)
            if not 1 <= port <= 65535:
                rejected += 1
                continue
            raw = host.removeprefix("[").removesuffix("]")
        else:
            port = None
        try:
            value = normalize_ioc(raw, kind)
        except ValueError:
            rejected += 1
            continue
        rows.append({"indicator": value, "type": kind, "source": "ThreatFox",
                     "port": port, "disposition": "review_only"})
    return rows, rejected


def _get_text(url):
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    return response.text


def _get_threatfox(key):
    response = requests.post(THREATFOX_URL, headers={"Auth-Key": key},
                             json={"query": "get_iocs", "days": 1}, timeout=20)
    response.raise_for_status()
    return response.json()


def build_review_report(live=False, threatfox_key=None):
    """Generate a review-only report; default fixtures never touch the network."""
    per_source, rows = {}, []
    for name, (url, kind) in COMMUNITY.items():
        try:
            sample = ("https://example.invalid/sample\ninvalid\n" if kind == "url"
                      else "192.0.2.10\ninvalid\n192.0.2.10\n")
            parsed, rejected = parse_text(_get_text(url) if live else sample, name, kind)
            per_source[name] = {"status": "fetched" if live else "fixture",
                                "valid_records": len(parsed), "rejected_records": rejected}
            rows.extend(parsed)
        except (requests.RequestException, ValueError):
            per_source[name] = {"status": "error", "valid_records": 0, "rejected_records": 0}
    key = threatfox_key or os.getenv("THREATFOX_AUTH_KEY")
    if live and not key:
        per_source["ThreatFox"] = {"status": "skipped_missing_key", "valid_records": 0, "rejected_records": 0}
    else:
        try:
            sample = {"query_status": "ok", "data": [
                {"ioc_type": "ip:port", "ioc": "198.51.100.10:443"},
                {"ioc_type": "domain", "ioc": "example.invalid"},
                {"ioc_type": "unsupported", "ioc": "bad"}]}
            parsed, rejected = parse_threatfox(_get_threatfox(key) if live else sample)
            per_source["ThreatFox"] = {"status": "fetched" if live else "fixture",
                                       "valid_records": len(parsed), "rejected_records": rejected}
            rows.extend(parsed)
        except (requests.RequestException, ValueError):
            per_source["ThreatFox"] = {"status": "error", "valid_records": 0, "rejected_records": 0}
    unique = {(r["source"], r["type"], r["indicator"], r.get("port")): r for r in rows}
    return {
        "mode": "live_lookup" if live else "synthetic_offline",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "metric_unit": "feed_indicators_not_soc_events",
        "source_results": per_source,
        "valid_records": len(rows),
        "unique_records": len(unique),
        "duplicates": len(rows) - len(unique),
        "by_type": dict(Counter(r["type"] for r in unique.values())),
        "database_writes": 0,
        "firewall_changes": 0,
    }
