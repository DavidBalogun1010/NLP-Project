import re


PERSONAL_DETAIL_LABEL = re.compile(
    r"^\s*(?:full\s+name|name|email|e-mail|phone|mobile|telephone|contact\s+number|"
    r"address|location|date\s+of\s+birth|dob|age|gender|sex|nationality|religion|"
    r"marital\s+status|race|ethnicity|disability|photograph|photo)\s*(?::|\||[-\u2013\u2014])",
    re.IGNORECASE,
)


def remove_labeled_personal_details(text):
    """Exclude clearly labeled identity/contact/demographic lines from matching."""
    return "\n".join(
        line for line in text.splitlines() if not PERSONAL_DETAIL_LABEL.match(line)
    )


def normalize_for_matching(text):
    """Normalize case and whitespace without stripping meaningful punctuation."""
    return " ".join(text.casefold().split())