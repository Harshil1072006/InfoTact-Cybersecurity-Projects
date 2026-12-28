# models.py
"""Data models for TIP indicators. Pydantic is a required dependency."""

from __future__ import annotations

import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from .utils import normalize_ioc


class Indicator(BaseModel):
    """Canonical representation of a threat indicator.
    Fields:
        indicator (str): IP, domain, URL, or file hash.
        type (str): One of "ip", "domain", "url", "hash".
        source (str): Name of the OSINT feed.
        observed_at (datetime.datetime | None): When the indicator was first seen.
        confidence (int | None): Optional confidence score (0‑100).
        tags (list[str] | None): Optional tags for categorisation.
        risk_score (int | None): Calculated danger level (0‑100).
        first_seen (datetime.datetime | None): Timestamp of first ingestion (set once by DB).
        last_seen (datetime.datetime | None): Timestamp of most recent ingestion (updated by DB).
    """

    indicator: str = Field(..., min_length=1)
    type: str = Field(..., pattern="^(ip|domain|url|hash)$")
    source: str = Field(..., min_length=1)
    observed_at: Optional[datetime.datetime] = None
    confidence: Optional[int] = Field(85, ge=0, le=100)
    tags: list[str] = Field(default_factory=list)
    risk_score: Optional[int] = Field(None, ge=0, le=100)
    # Lifecycle timestamps — populated/managed by the database layer (db.py)
    first_seen: Optional[datetime.datetime] = None
    last_seen: Optional[datetime.datetime] = None

    def calculate_risk(self) -> None:
        """Calculate a risk score based on real heuristics."""
        base_score = self.confidence if self.confidence is not None else 50

        # 1. Tag Severity
        tag_score = 0
        critical_tags = {"malware", "c2", "ransomware", "trojan", "botnet", "phishing"}
        high_tags = {"exploited", "attack", "compromised", "bruteforce"}
        medium_tags = {"scanner", "spam", "tor", "proxy", "vpn"}

        for tag in {t.strip().lower() for t in self.tags if t.strip()}:
            if tag in critical_tags:
                tag_score += 30
            elif tag in high_tags:
                tag_score += 20
            elif tag in medium_tags:
                tag_score += 10
            else:
                tag_score += 5

        # 2. Source Reliability
        source_weights = {"AbuseIPDB": 15, "VirusTotal": 10, "AlienVault": 5}
        source_score = source_weights.get(self.source, 0)

        # 3. Indicator Type Modifier
        type_score = 0
        if self.type == "hash":
            type_score = 10
        elif self.type in ("domain", "url"):
            type_score = 5

        # 4. Time Decay (Aging)
        decay = 0
        if self.observed_at:
            now = datetime.datetime.now(datetime.timezone.utc)
            days_old = max(0, (now - self.observed_at).days)
            if days_old > 90:
                decay = 50
            elif days_old > 30:
                decay = 25
            elif days_old > 7:
                decay = 10

        raw_score = base_score + tag_score + source_score + type_score - decay
        self.risk_score = max(0, min(raw_score, 100))

    @field_validator("indicator", "source", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return v.strip() if isinstance(v, str) else v

    @field_validator("observed_at", "first_seen", "last_seen")
    @classmethod
    def normalize_datetime(cls, v: Optional[datetime.datetime]) -> Optional[datetime.datetime]:
        if v is None:
            return None
        # Feed dates without an offset are interpreted as UTC.
        if v.tzinfo is None:
            v = v.replace(tzinfo=datetime.timezone.utc)
        return v.astimezone(datetime.timezone.utc)

    @model_validator(mode="after")
    def validate_indicator(self):
        self.indicator = normalize_ioc(self.indicator, self.type)
        return self
