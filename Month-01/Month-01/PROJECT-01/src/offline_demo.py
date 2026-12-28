"""Generate a synthetic, read-only TIP triage report with no service connections."""

from collections import Counter

from .models import Indicator

# Documentation-purpose values, never live feed addresses.
SAMPLE = [
    {"indicator": "192.0.2.12", "type": "ip", "source": "Synthetic", "confidence": 65, "tags": ["malware"]},
    {"indicator": "198.51.100.21", "type": "ip", "source": "Synthetic", "confidence": 45, "tags": ["scanner"]},
    {"indicator": "example.invalid", "type": "domain", "source": "Synthetic", "confidence": 50, "tags": ["phishing"]},
    {"indicator": "https://example.invalid/fixture", "type": "url", "source": "Synthetic", "confidence": 40},
    {"indicator": "a" * 64, "type": "hash", "source": "Synthetic", "confidence": 60},
    {"indicator": "not an ip", "type": "ip", "source": "Synthetic", "confidence": 100},
]


def build_demo_report() -> dict:
    """Produce reproducible triage results without DB, HTTP, or host changes."""
    rows = []
    invalid_count = 0
    for raw in SAMPLE:
        try:
            indicator = Indicator(**raw)
        except ValueError:
            invalid_count += 1
            continue
        indicator.calculate_risk()
        rows.append({
            "indicator": indicator.indicator,
            "type": indicator.type,
            "source": indicator.source,
            "risk_score": indicator.risk_score,
            "disposition": "review" if indicator.risk_score >= 90 else "observe",
        })
    rows.sort(key=lambda row: (-row["risk_score"], row["indicator"]))
    return {
        "mode": "synthetic-offline",
        "raw_count": len(SAMPLE),
        "validated_count": len(rows),
        "rejected_count": invalid_count,
        "by_type": dict(Counter(row["type"] for row in rows)),
        "review_count": sum(row["disposition"] == "review" for row in rows),
        "indicators": rows,
    }
