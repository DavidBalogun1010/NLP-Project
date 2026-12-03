# Architecture (Initial Foundation)

The prototype uses Django for local web pages, authentication, and role-based access. SQLite stores local portal data. The `accounts` app contains the custom user model, applicant self-registration, and role-protected dashboards. The `jobs` app stores illustrative job posts, exposes open posts to applicant accounts, and restricts posting management to HR accounts. The `applications` app stores one synthetic application per applicant/job pair, validates local PDF/DOCX uploads, and retains per-document processing status and explicit evidence records. Full extracted CV text remains in memory only. The `screening` modules perform PDF/DOCX extraction and phrase-based criterion matching; scoring and ranking are not implemented yet.

Planned boundaries:

- `jobs`: illustrative job postings and job-specific criteria (implemented in Week 2).
- `applications`: applicant submissions, upload validation, processing status, and evidence persistence (Weeks 3-4).
- `screening`: PDF/DOCX text extraction, conservative normalization, editable phrase aliases, and explicit criterion matching. OCR, scoring, and ranking are not implemented.
- `evaluation`: synthetic-data experiments and ranking/extraction metrics.

Matching and evaluation logic will remain separate from Django views. This phase is local-only and synthetic-data-only; deployment and live applicant use are out of scope.

## Week 5 matching and score calculations

- **Keyword baseline:** the number of distinct required-skill, preferred-skill, qualification, and experience criteria found divided by the number of such criteria defined for that job, multiplied by 100. Mandatory criteria are excluded. Explicit aliases are canonicalized so, for example, `MS Excel` and `Microsoft Excel` count once within the same criterion category.
- **Skills:** `(2 x required skills found + 1 x preferred skills found) / (2 x required skills defined + 1 x preferred skills defined) x 100`. An undefined category contributes no denominator.
- **Qualifications and experience:** criteria found divided by criteria defined for that component, multiplied by 100. These are explicit phrase-evidence counts, not qualification equivalence or inferred years of experience.
- **Similarity:** cosine similarity between TF-IDF vectors for the job profile and each CV, multiplied by 100. Candidate text is first projected onto tokens present in that job description, its structured criteria, and documented aliases, so unrelated tokens such as appended names/addresses do not change the vector. The vectorizer is fitted separately per job on that profile plus all successfully parsed applications for that job. It uses no relevance labels; scores can change if the comparison applicant set changes. This is lexical matching, not semantic interpretation.
- **Proposed total:** the weighted mean of defined components using the configured initial weights (skills 0.40, qualifications 0.25, experience 0.20, similarity 0.15). If a job defines no criteria for a structured component, that component is omitted and the remaining weights are proportionally renormalized. Failed document extraction receives no score.

The structured phrase evidence and document similarity may overlap. Clearly labeled identity/contact/demographic lines are excluded from matching; unlabeled personal text is not reliably identifiable, so synthetic tests and the prototype still require human review. The overlap is displayed as a limitation; the initial weights are illustrative assumptions, not empirically optimized values. Mandatory eligibility evidence remains separate from both methods and never triggers an automatic outcome.