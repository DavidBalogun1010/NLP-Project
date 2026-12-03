from dataclasses import dataclass
import re

from screening.preprocessing import normalize_for_matching, remove_labeled_personal_details
from screening.skill_dictionary import QUALIFICATION_ALIASES, SKILL_ALIASES


@dataclass(frozen=True)
class EvidenceMatch:
    category: str
    criterion: str
    status: str
    matched_phrase: str = ""
    snippet: str = ""


def _criteria_from_lines(value):
    return [line.strip() for line in value.splitlines() if line.strip()]


def _aliases_for(category, criterion):
    normalized_criterion = normalize_for_matching(criterion)
    dictionaries = (SKILL_ALIASES, QUALIFICATION_ALIASES)
    if category in {"required_skill", "preferred_skill"}:
        dictionary = dictionaries[0]
    elif category == "qualification":
        dictionary = dictionaries[1]
    else:
        dictionary = {}

    for canonical, aliases in dictionary.items():
        normalized_aliases = {normalize_for_matching(alias) for alias in aliases}
        if normalized_criterion == normalize_for_matching(canonical) or normalized_criterion in normalized_aliases:
            return aliases
    return (criterion,)


def _criterion_identity(category, criterion):
    normalized_criterion = normalize_for_matching(criterion)
    dictionaries = (SKILL_ALIASES, QUALIFICATION_ALIASES)
    if category in {"required_skill", "preferred_skill"}:
        dictionary = dictionaries[0]
    elif category == "qualification":
        dictionary = dictionaries[1]
    else:
        dictionary = {}

    for canonical, aliases in dictionary.items():
        normalized_aliases = {normalize_for_matching(alias) for alias in aliases}
        if normalized_criterion == normalize_for_matching(canonical) or normalized_criterion in normalized_aliases:
            return normalize_for_matching(canonical)
    return normalized_criterion


def _find_phrase(text, category, criterion):
    candidates = []
    for alias in _aliases_for(category, criterion):
        pattern = re.compile(rf"(?<!\w){re.escape(alias)}(?!\w)", re.IGNORECASE)
        match = pattern.search(text)
        if match:
            candidates.append((match.start(), -len(match.group()), match))
    if not candidates:
        return None
    return min(candidates, key=lambda candidate: (candidate[0], candidate[1]))[2]


def _evidence_snippet(text, start, end, limit=200):
    left = max(0, start - limit // 2)
    right = min(len(text), end + limit // 2)
    snippet = " ".join(text[left:right].split())
    if len(snippet) > limit:
        snippet = snippet[: limit - 3].rstrip() + "..."
    return snippet


def extract_job_evidence(text, job):
    """Match explicit job criteria to text; never infer absent requirements."""
    text = remove_labeled_personal_details(text)
    criteria = (
        ("required_skill", job.required_skills),
        ("preferred_skill", job.preferred_skills),
        ("qualification", job.qualifications),
        ("experience", job.experience_criteria),
        ("mandatory_criterion", job.eligibility_rules),
    )
    results = []
    seen = set()
    for category, value in criteria:
        for criterion in _criteria_from_lines(value):
            identity = (category, _criterion_identity(category, criterion))
            if identity in seen:
                continue
            seen.add(identity)
            match = _find_phrase(text, category, criterion)
            if match is None:
                results.append(EvidenceMatch(category, criterion, "not_found"))
            else:
                results.append(
                    EvidenceMatch(
                        category,
                        criterion,
                        "found",
                        match.group(0),
                        _evidence_snippet(text, match.start(), match.end()),
                    )
                )
    return results