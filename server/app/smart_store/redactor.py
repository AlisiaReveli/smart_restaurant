import re

SENSITIVE_PATTERNS: list[tuple[str, str]] = [
    (r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b", "[REDACTED_CARD]"),
    (r"\b\d{3}-\d{2}-\d{4}\b", "[REDACTED_SSN]"),
    (r"(?i)(password|pwd|secret)\s*[:=]\s*\S+", "[REDACTED_CREDENTIAL]"),
    (r"ghp_[A-Za-z0-9_]{36,}", "[REDACTED_TOKEN]"),
    (r"sk-[A-Za-z0-9]{20,}", "[REDACTED_API_KEY]"),
    (r"(?i)(cvv|cvc)\s*[:=]?\s*\d{3,4}", "[REDACTED_CVV]"),
    (r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "[REDACTED_EMAIL]"),
    (r"(?<!\d)(\+?\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)", "[REDACTED_PHONE]"),
]


def redact(text: str) -> str:
    for pattern, replacement in SENSITIVE_PATTERNS:
        text = re.sub(pattern, replacement, text)
    return text


def contains_sensitive(text: str) -> bool:
    return any(re.search(p, text) for p, _ in SENSITIVE_PATTERNS)
