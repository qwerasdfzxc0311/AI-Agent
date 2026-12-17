"""Defensive IOC extraction from user-provided or lawfully obtained reports.

No credential harvesting, marketplace access, exploit logic or active scanning.
"""
from __future__ import annotations

import hashlib
import ipaddress
import re
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Indicator:
    kind: str
    value: str
    source: str = "supplied_text"


class IOCExtractor:
    _hashes = re.compile(r"(?i)\b(?:[a-f0-9]{32}|[a-f0-9]{40}|[a-f0-9]{64})\b")
    _ips = re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])")
    _domains = re.compile(r"(?i)\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+(?:[a-z]{2,63})\b")
    _emails = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,63}\b")

    def extract(self, text: str) -> list[dict[str, str]]:
        if not isinstance(text, str):
            raise TypeError("text must be a string")
        # Common report defanging formats are normalized only for IOC parsing.
        normalized = text.replace("[.]", ".").replace("(.)", ".")
        normalized = re.sub(r"(?i)\bhxxps://", "https://", normalized)
        normalized = re.sub(r"(?i)\bhxxp://", "http://", normalized)
        found: dict[tuple[str, str], Indicator] = {}

        for match in self._hashes.findall(normalized):
            kind = {32: "md5", 40: "sha1", 64: "sha256"}[len(match)]
            found[(kind, match.lower())] = Indicator(kind, match.lower())

        for match in self._ips.findall(normalized):
            try:
                address = ipaddress.ip_address(match)
            except ValueError:
                continue
            if address.is_global:
                found[("ipv4", str(address))] = Indicator("ipv4", str(address))

        for match in self._emails.findall(normalized):
            found[("email", match.lower())] = Indicator("email", match.lower())

        for match in self._domains.findall(normalized):
            domain = match.lower().rstrip(".")
            if domain not in {"example.com", "example.org", "example.net"}:
                found[("domain", domain)] = Indicator("domain", domain)

        return [asdict(item) for _, item in sorted(found.items())]

    @staticmethod
    def fingerprint(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()
