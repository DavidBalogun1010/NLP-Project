from screening.config import SCORE_CONFIGURATION, SCORE_WEIGHTS, validate_score_weights
from screening.matching import job_matching_text, keyword_baseline, tfidf_cosine_scores


STRUCTURED_CATEGORIES = {
    "skills": ("required_skill", "preferred_skill"),
    "qualifications": ("qualification",),
    "experience": ("experience",),
}
REQUIRED_SKILL_WEIGHT = 2
PREFERRED_SKILL_WEIGHT = 1


def _component_score(records, categories, category_weights=None):
    selected = [record for record in records if record.category in categories]
    if not selected:
        return None

    if category_weights is None:
        denominator = len(selected)
        numerator = sum(record.status == "found" for record in selected)
    else:
        denominator = sum(category_weights[record.category] for record in selected)
        numerator = sum(
            category_weights[record.category]
            for record in selected
            if record.status == "found"
        )
    return (numerator / denominator) * 100 if denominator else None


def _component_evidence_details(records, component):
    if component == "skills":
        selected = [
            record
            for record in records
            if record.category in STRUCTURED_CATEGORIES["skills"]
        ]
        point_weights = {
            "required_skill": REQUIRED_SKILL_WEIGHT,
            "preferred_skill": PREFERRED_SKILL_WEIGHT,
        }
        weighted_total = sum(point_weights[record.category] for record in selected)
        weighted_found = sum(
            point_weights[record.category]
            for record in selected
            if record.status == "found"
        )
        return {
            "found": sum(record.status == "found" for record in selected),
            "total": len(selected),
            "weighted_found": weighted_found,
            "weighted_total": weighted_total,
        }

    categories = STRUCTURED_CATEGORIES.get(component)
    if not categories:
        return {"found": None, "total": None}
    selected = [record for record in records if record.category in categories]
    return {
        "found": sum(record.status == "found" for record in selected),
        "total": len(selected),
    }


def _application_records(application):
    records = getattr(application, "evidence_records", ())
    if hasattr(records, "all"):
        return list(records.all())
    return list(records)


def score_job_applications(job, applications, document_texts, weights=None):
    """Score one job's applicant set with a keyword and structured TF-IDF method."""
    score_weights = dict(SCORE_WEIGHTS if weights is None else weights)
    validate_score_weights(score_weights)

    processable = [
        application
        for application in applications
        if application.pk in document_texts
        and getattr(application, "extraction_status", "processed") == "processed"
    ]
    texts = {application.pk: document_texts[application.pk] for application in processable}
    similarities = tfidf_cosine_scores(job_matching_text(job), texts)
    results = {}

    for application in applications:
        records = _application_records(application)
        if application not in processable:
            results[application.pk] = {
                "keyword_score": None,
                "keyword_found": 0,
                "keyword_total": 0,
                "components": {name: None for name in score_weights},
                "total_score": None,
                "active_weights": {},
                "contributions": {},
                "contribution_details": [],
                "evidence_counts": {
                    name: _component_evidence_details(records, name)
                    for name in score_weights
                },
                "eligibility_evidence": [
                    record for record in records if record.category == "mandatory_criterion"
                ],
                "matched_evidence": [
                    record
                    for record in records
                    if record.status == "found" and record.category != "mandatory_criterion"
                ],
                "missing_evidence": [
                    record
                    for record in records
                    if record.status == "not_found" and record.category != "mandatory_criterion"
                ],
                "unscored_reason": "Document extraction failed; no relevance score was calculated.",
            }
            continue

        document_text = texts[application.pk]
        baseline, baseline_found, baseline_total = keyword_baseline(job, document_text)
        skills = _component_score(
            records,
            STRUCTURED_CATEGORIES["skills"],
            {
                "required_skill": REQUIRED_SKILL_WEIGHT,
                "preferred_skill": PREFERRED_SKILL_WEIGHT,
            },
        )
        qualifications = _component_score(
            records, STRUCTURED_CATEGORIES["qualifications"]
        )
        experience = _component_score(
            records, STRUCTURED_CATEGORIES["experience"]
        )
        similarity = similarities.get(application.pk)
        components = {
            "skills": skills,
            "qualifications": qualifications,
            "experience": experience,
            "similarity": similarity,
        }
        active_components = {
            name: score for name, score in components.items() if score is not None
        }
        active_weight = sum(score_weights[name] for name in active_components)
        total_score = (
            sum(score_weights[name] * score for name, score in active_components.items())
            / active_weight
            if active_weight
            else None
        )
        active_weights = {
            name: score_weights[name] / active_weight
            for name in active_components
        } if active_weight else {}
        results[application.pk] = {
            "keyword_score": baseline,
            "keyword_found": baseline_found,
            "keyword_total": baseline_total,
            "components": components,
            "total_score": total_score,
            "active_weights": active_weights,
            "contributions": {
                name: active_weights[name] * score
                for name, score in active_components.items()
            },
            "contribution_details": [
                {
                    "name": name,
                    "weight": active_weights[name],
                    "contribution": active_weights[name] * score,
                    **_component_evidence_details(records, name),
                }
                for name, score in active_components.items()
            ],
            "evidence_counts": {
                name: _component_evidence_details(records, name)
                for name in score_weights
            },
            "eligibility_evidence": [
                record for record in records if record.category == "mandatory_criterion"
            ],
            "matched_evidence": [
                record
                for record in records
                if record.status == "found" and record.category != "mandatory_criterion"
            ],
            "missing_evidence": [
                record
                for record in records
                if record.status == "not_found" and record.category != "mandatory_criterion"
            ],
            "unscored_reason": "",
        }
    return results