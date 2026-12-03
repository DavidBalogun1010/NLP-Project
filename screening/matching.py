import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from screening.evidence_extraction import extract_job_evidence
from screening.preprocessing import normalize_for_matching, remove_labeled_personal_details
from screening.skill_dictionary import QUALIFICATION_ALIASES, SKILL_ALIASES


TECHNICAL_TOKEN_PATTERN = re.compile(
    r"\.NET|[A-Za-z0-9]+(?:[+#./-][A-Za-z0-9+#./-]*)*",
    re.IGNORECASE,
)


def technical_tokenizer(text):
    return TECHNICAL_TOKEN_PATTERN.findall(text)


def keyword_baseline(job, document_text):
    """Return distinct explicit job-criterion hits and their denominator."""
    evidence = extract_job_evidence(document_text, job)
    criterion_results = [
        item
        for item in evidence
        if item.category != "mandatory_criterion"
    ]
    denominator = len(criterion_results)
    if not denominator:
        return None, 0, 0
    found = sum(item.status == "found" for item in criterion_results)
    return (found / denominator) * 100, found, denominator


def job_matching_text(job):
    parts = [job.description]
    criterion_groups = (
        (job.required_skills, SKILL_ALIASES),
        (job.preferred_skills, SKILL_ALIASES),
        (job.qualifications, QUALIFICATION_ALIASES),
        (job.experience_criteria, {}),
    )
    for criteria, aliases in criterion_groups:
        for criterion in criteria.splitlines():
            criterion = criterion.strip()
            if not criterion:
                continue
            parts.append(criterion)
            normalized = normalize_for_matching(criterion)
            for canonical, values in aliases.items():
                alias_set = {normalize_for_matching(value) for value in values}
                if normalized == normalize_for_matching(canonical) or normalized in alias_set:
                    parts.extend(values)
    return "\n".join(parts)


def tfidf_cosine_scores(job_text, documents):
    """Fit job-scoped TF-IDF after excluding tokens outside the job vocabulary."""
    if not documents or not normalize_for_matching(job_text):
        return {key: None for key in documents}

    keys = list(documents)
    job_tokens = set(technical_tokenizer(normalize_for_matching(job_text)))
    projected_documents = {
        key: " ".join(
            token
            for token in technical_tokenizer(remove_labeled_personal_details(documents[key]))
            if token.casefold() in job_tokens
        )
        for key in keys
    }
    corpus = [job_text, *(projected_documents[key] for key in keys)]
    vectorizer = TfidfVectorizer(
        tokenizer=technical_tokenizer,
        token_pattern=None,
        preprocessor=normalize_for_matching,
        lowercase=False,
    )
    try:
        matrix = vectorizer.fit_transform(corpus)
    except ValueError:
        return {key: None for key in keys}

    similarities = cosine_similarity(matrix[1:], matrix[0:1]).ravel()
    return {key: float(similarity * 100) for key, similarity in zip(keys, similarities)}