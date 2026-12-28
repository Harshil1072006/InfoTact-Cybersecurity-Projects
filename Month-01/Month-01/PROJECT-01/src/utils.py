"""Strict, non-networked validation of IP, domain, URL and hash indicators."""

from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlsplit

IP_RE = re.compile(r"^(?:(?:25[0-5]|2[0-4]\d|(?:1\d\d|[1-9]?\d))\.){3}(?:25[0-5]|2[0-4]\d|(?:1\d\d|[1-9]?\d))\Z")
HASH_RE = re.compile(r"^[a-fA-F0-9]{32}(?:[a-fA-F0-9]{8}|[a-fA-F0-9]{32}|[a-fA-F0-9]{96})?\Z")
_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\Z")


def is_valid_ip(ip: str) -> bool:
    """Return whether the value is an unambiguous IPv4 literal."""
    try:
        return isinstance(ip, str) and ipaddress.ip_address(ip).version == 4
    except ValueError:
        return False


def is_valid_ipv6(ip: str) -> bool:
    """Return whether the value is an unscoped IPv6 literal."""
    try:
        return isinstance(ip, str) and "%" not in ip and ipaddress.ip_address(ip).version == 6
    except ValueError:
        return False


def is_valid_any_ip(ip: str) -> bool:
    return is_valid_ip(ip) or is_valid_ipv6(ip)


def _normalize_domain(host: str) -> str:
    # A trailing root dot is legal DNS notation. Normalize case and IDNA.
    try:
        host = host.removesuffix(".").encode("idna").decode("ascii").lower()
    except UnicodeError as exc:
        raise ValueError("Invalid domain") from exc
    labels = host.split(".")
    if (
        len(host) > 253 or len(labels) < 2 or labels[-1].isdigit()
        or any(not _LABEL.fullmatch(label) for label in labels)
    ):
        raise ValueError("Invalid domain")
    return host


def normalize_ioc(value: str, indicator_type: str) -> str:
    """Validate without DNS lookups or opening URLs, returning a canonical value."""
    if not isinstance(value, str):
        raise ValueError("Indicator must be text")
    value = value.strip()
    if not value or len(value) > 4096 or any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in value):
        raise ValueError("Invalid indicator text")
    if indicator_type == "ip":
        if not is_valid_any_ip(value):
            raise ValueError("Invalid IP address")
        return str(ipaddress.ip_address(value))
    if indicator_type == "hash":
        if not HASH_RE.fullmatch(value):
            raise ValueError("Invalid hash length or characters")
        return value.lower()
    if indicator_type == "domain":
        return _normalize_domain(value)
    if indicator_type == "url":
        try:
            parsed = urlsplit(value)
            if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname or parsed.username is not None or parsed.password is not None:
                raise ValueError("Unsupported URL")
            if parsed.port is not None and not 1 <= parsed.port <= 65535:
                raise ValueError("Invalid URL port")
            if not is_valid_any_ip(parsed.hostname):
                _normalize_domain(parsed.hostname)
        except ValueError as exc:
            raise ValueError("Invalid HTTP(S) URL") from exc
        return value
    raise ValueError("Unsupported indicator type")


def classify_ioc(value: str) -> str:
    """Classify validated IOCs; malformed values raise ValueError instead of becoming IPs."""
    value = value.strip()
    if value.lower().startswith(("http://", "https://")):
        kind = "url"
    elif is_valid_any_ip(value):
        kind = "ip"
    elif HASH_RE.fullmatch(value):
        kind = "hash"
    else:
        kind = "domain"
    normalize_ioc(value, kind)
    return kind
