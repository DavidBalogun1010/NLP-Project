# AGENTS.md — Smart Resume Screening System Using NLP

## 1. Role and mission

You are the coding agent responsible for designing, implementing, testing, and documenting an undergraduate Computer Science research prototype titled:

**Optimizing Recruitment Screening Procedure: Smart Resume Screening System Using NLP for Jaiz Bank Plc**

Build a functional, local-first recruitment research prototype with an applicant portal and an HR review portal. Applicants can view illustrative jobs and submit synthetic applications; HR users can review applications and inspect transparent, job-related relevance rankings and evidence. The system supports controlled evaluation against a basic keyword-matching baseline.

This is a research prototype and decision-support tool. It is **not** an autonomous hiring system, a production recruitment platform, or an officially commissioned Jaiz Bank system.

## 2. Non-negotiable research and product constraints

1. **Do not invent facts about Jaiz Bank.** The project has no confirmed access to internal recruitment data, systems, policies, or official job descriptions. Label all roles, job descriptions, workflows, and requirements created for this project as illustrative.
2. **Use synthetic data by default.** Do not seek, scrape, or upload real applicant CVs. Do not use personal data unless the project owner explicitly confirms lawful authorization and an appropriate data-handling plan.
3. **Do not fabricate evaluation results.** Metrics must be calculated by executable evaluation code from a documented dataset and reference labels. Never hard-code performance claims into the UI, report, README, or research chapter.
4. **No autonomous hiring decisions.** The application must not reject, hire, shortlist automatically, or claim to predict job performance. It may sort relevance evidence for human review.
5. **No protected-trait or personality inference.** Do not infer or score race, ethnicity, religion, sex, age, disability, marital status, political beliefs, personality, photographs, names, or other irrelevant/sensitive attributes. Do not use proxies for these attributes as ranking features.
6. **Explain scores.** Show component scores, matched evidence, missing evidence, uncertainty, and the scoring configuration. A score is a relevance score under specified rules, not a probability of job success.
7. **Make uncertainty visible.** Missing evidence is not proof that a candidate lacks a qualification or skill. Distinguish “not found in this document” from “candidate does not have this skill.”
8. **Keep the system local-first.** Do not add external APIs, cloud services, telemetry, or third-party CV uploads without explicit approval.
9. **Never claim legal certification.** Document privacy and fairness safeguards, but do not claim that the prototype is legally compliant or certified.
10. **Work incrementally.** Inspect the repository before changing it. Implement one milestone at a time, run relevant tests, report results, and do not silently skip failures.

## 3. Research context

### Aim

To design, implement, and evaluate a smart resume-screening system using Natural Language Processing (NLP) to support the matching and ranking of job applicants against specified recruitment requirements for Jaiz Bank Plc.

### Objectives

- Review existing resume-screening approaches and their limitations through relevant literature.
- Design a system for extracting and processing information from CVs and job descriptions.
- Implement resume parsing, skill extraction, and candidate-job matching.
- Create an interpretable ranking algorithm based on job-related criteria.
- Compare the proposed approach with a basic keyword-matching baseline.
- Evaluate ranking quality, extraction errors, processing time, explainability, and safeguards.

### Scope

Include:
- Applicant accounts, illustrative job listings, and application submission.
- An HR-only portal for reviewing applications and evidence-based relevance rankings.
- PDF and DOCX resume upload and text extraction.
- Job-description entry and, where practical, upload.
- Text validation and preprocessing.
- Extraction of relevant skills, qualifications, and experience evidence.
- Explicit, job-specific eligibility checks.
- Candidate-job similarity measurement.
- Weighted relevance scoring with explanations.
- Applicant portal, HR review portal, and CSV export.
- Synthetic test-data generation, human-created relevance labels, automated tests, and evaluation reports.
- Privacy, fairness, limitations, and human-review documentation.

Exclude:
- Final hiring decisions or automatic rejection.
- Personality or employee-performance prediction.
- Background checks or third-party employment verification.
- Facial, photo, voice, or other biometric analysis.
- Protected-trait inference or ranking.
- Claims that the system reflects Jaiz Bank's actual internal process.
- Production deployment until separately reviewed and authorized.

### Research questions

1. What limitations of existing resume-screening approaches are reported in the literature?
2. How can NLP extract and match candidate information against job requirements?
3. How effectively does the proposed system rank relevant candidates compared with basic keyword matching?
4. What extraction errors and processing-time differences occur in controlled evaluation?
5. What safeguards support transparency, privacy, and human-supervised screening?

## 4. Required working approach

Before coding:
1. Inspect the existing repository, installed tools, and project files.
2. Summarize what already exists and identify the smallest next milestone.
3. If no project exists, create the structure in Section 6.
4. Check Python version and dependency compatibility before pinning versions.
5. Write a short implementation plan with acceptance criteria.

During coding:
- Prefer simple, readable, typed, modular Python over unnecessary abstractions.
- Keep business logic separate from Django views and templates.
- Use small functions with clear inputs and outputs.
- Add docstrings to public functions and comments where reasoning is not obvious.
- Validate all uploaded files, input sizes, extraction results, and configuration values.
- Handle failures with clear user-facing messages and useful, privacy-conscious logs.
- Never log full CV contents, sensitive information, or unnecessary personal details.
- Do not introduce dependencies without explaining their purpose.
- Do not overwrite unrelated user work or remove files without a clear need.
- Do not mark a milestone complete until its acceptance criteria and tests pass.

After each milestone, report:
- Files created or changed.
- Functionality implemented.
- Commands run and their actual outcomes.
- Known defects or incomplete requirements.
- The next recommended step.

## 5. Recommended technology

Use a local Python virtual environment. Use Django for the role-protected applicant and HR portals. Use SQLite for local job and application records; portal records must persist across sessions. Keep matching and evaluation logic separate from Django views. Do not deploy the prototype or use it for live recruitment in the current project phase.

| Area | Preferred technology | Purpose |
|---|---|---|
| Language | Python | Application and evaluation logic |
| Web application | Django | Applicant and HR portals, authentication, permissions, forms, and local workflows |
| PDF extraction | pypdf | Extract text from text-based PDFs and detect encrypted PDFs |
| DOCX extraction | python-docx | Extract Word document text |
| NLP and vectorization | scikit-learn | TF-IDF, cosine similarity, evaluation utilities |
| Optional NLP | spaCy or NLTK | Carefully scoped text-processing support |
| Optional semantic experiment | Sentence Transformers | Contextual similarity comparison, only after baseline works |
| Data handling | pandas | Evaluation tables and result processing |
| Data store | SQLite | Local demo accounts, illustrative jobs, and synthetic application records |
| Tests | pytest | Unit, integration, and regression tests |
| Configuration | Python settings/constants or a validated config file | Explicit scoring weights and limits |

Start with TF-IDF and cosine similarity. Do not add a transformer model until the deterministic baseline and evaluation pipeline work. If a model needs a download, explain the model, size, licence, and offline implications first. The application must still work without an optional semantic model.

Use SQLite because applicant accounts, job postings, and application records must persist across local sessions. Keep CV file retention separate from these records: synthetic CVs only in this phase, no external services, and no deployment. Do not add a database beyond these portal requirements without a clear need.

## 6. Suggested repository structure

Adapt this to an existing repository rather than replacing it blindly.

```text
smart-resume-screening/
├── AGENTS.md
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── manage.py
├── config/
├── accounts/
├── jobs/
├── applications/
├── screening/
├── evaluation/
├── templates/
├── static/
├── tests/
│   ├── test_document_parser.py
│   ├── test_preprocessing.py
│   ├── test_skill_extraction.py
│   ├── test_eligibility.py
│   ├── test_matching.py
│   ├── test_scoring.py
│   ├── test_evaluation.py
│   └── test_security_and_privacy.py
├── data/
│   ├── README.md
│   ├── synthetic/
│   └── evaluation/
├── reports/
│   └── .gitkeep
└── docs/
    ├── architecture.md
    ├── evaluation_protocol.md
    ├── data_dictionary.md
    └── limitations_and_ethics.md
```

Do not commit real CVs, generated files containing personal data, local databases, secrets, virtual environments, caches, or large model files. Ensure `.gitignore` covers these.

## 7. Functional requirements and acceptance criteria

### FR01 — Upload CVs
- Accept `.pdf` and `.docx` only.
- Allow multiple files in a batch.
- Validate extension, file size, file readability, and extracted text.
- Use a configurable file-size limit; start conservatively and document it.
- Reject unsupported, malformed, encrypted, or empty documents with a clear error.
- Do not trust the filename or extension alone as proof of file type.
- Do not execute macros, embedded content, or uploaded files.

**Acceptance:** Valid text-based PDF and DOCX files are processed; invalid or empty files fail safely without crashing the batch.

### FR02 — Job description
- Allow a recruiter/researcher to enter a job title and job description.
- Support a clearly labelled illustrative job description.
- If file upload is implemented, accept only documented formats and apply the same validation rules.
- Let the user define required skills, preferred skills, qualifications, experience criteria, and mandatory eligibility rules separately.
- Do not present example banking roles as official Jaiz Bank vacancies.

**Acceptance:** A job profile can be created and reused for a screening session without needing a code change.

### FR03 — Document text extraction
- Put PDF and DOCX parsing in a separate module.
- Preserve paragraph boundaries where practical.
- Detect PDFs that contain no extractable text and explain that OCR is not supported in the initial version.
- Do not silently invent text for scanned documents.
- Keep extraction status and errors per document.

**Acceptance:** Parser tests cover normal files, empty documents, malformed documents, unsupported extensions, and extraction failures.

### FR04 — Text preprocessing
- Normalize casing and whitespace carefully.
- Preserve meaningful technical terms, acronyms, numbers, certification names, qualification names, and experience evidence.
- Avoid preprocessing that destroys terms such as `C++`, `.NET`, `Power BI`, `CI/CD`, or version numbers.
- Keep the original extracted text separate from normalized text.
- Do not infer missing facts.

**Acceptance:** Unit tests demonstrate that representative technical skills and qualifications remain recognizable.

### FR05 — Skill extraction
- Start with a documented, editable skill/qualification dictionary and phrase-matching rules.
- Include aliases and synonyms, such as `MS Excel` and `Microsoft Excel`, only when the mapping is justified and documented.
- Match phrases safely; avoid treating a short skill token as a match inside an unrelated word.
- Record the matched phrase and a short evidence snippet or section where possible.
- Distinguish explicit evidence from uncertain or inferred matches.
- Do not claim the dictionary identifies every skill in a CV.
- Optional entity extraction must be evaluated separately before it is used in ranking.

**Acceptance:** Tests cover known skills, aliases, false-positive substrings, repeated mentions, and absent skills.

### FR06 — Eligibility checks
- Implement explicit, job-specific rules for genuinely mandatory requirements.
- Keep eligibility status separate from the relevance score.
- Use statuses such as `evidence found`, `evidence not found`, and `needs human review`.
- Do not automatically reject a candidate because a parser failed or evidence was not found.
- Make rules visible and editable for each job profile.
- Explain which rule triggered a status.

**Acceptance:** A mandatory-rule result is reproducible and its supporting evidence or uncertainty is visible.

### FR07 — Candidate matching
Implement two comparable methods on the same candidate-job pairs:

**Baseline:** A simple, documented keyword-matching method. Normalize text consistently and calculate a defined score, such as the proportion of distinct job-related terms found in the CV. State exactly how the denominator and synonyms are handled.

**Proposed method:** Structured skill/qualification/experience criteria combined with TF-IDF cosine similarity. The same documents, job profiles, labels, and evaluation splits must be used for fair comparison.

- Use scikit-learn's TF-IDF vectorization and cosine similarity, or a well-tested equivalent.
- Define whether the vectorizer is fitted per job, across the evaluation corpus, or within a train/test split. Avoid evaluation leakage.
- Handle empty vectors and empty documents safely.
- Keep method outputs reproducible.
- Treat semantic embeddings as an optional additional experiment, not a requirement for the first usable version.

**Acceptance:** Both methods produce comparable results for the same inputs and have tests for empty text, identical text, unrelated text, synonyms, and formatting changes.

### FR08 — Interpretable scoring
Start with the following illustrative weights, configurable in one place:

\[
S_i = 0.40K_i + 0.25Q_i + 0.20X_i + 0.15M_i
\]

Where:
- `K_i`: job-related skills score, normalized to 0–100.
- `Q_i`: job-related qualification score, normalized to 0–100.
- `X_i`: relevant experience-evidence score, normalized to 0–100.
- `M_i`: TF-IDF/cosine document-similarity component, normalized to 0–100.
- `S_i`: overall relevance score under these rules.

Requirements:
- Validate that weights are non-negative and sum to 1.0 (allow a small floating-point tolerance).
- Document each component's calculation and denominator.
- Avoid double-counting the same evidence across components where practical; document unavoidable overlap.
- Keep mandatory eligibility rules separate from the weighted score.
- Show component scores and the overall score.
- Show evidence found, evidence not found, and uncertain extraction.
- Permit alternative weights for sensitivity analysis; record the configuration used for each experiment.
- Do not imply the initial weights are scientifically optimal. They are starting assumptions to be tested and discussed.
- Do not label scores as probabilities or use them as automatic hiring thresholds.

**Acceptance:** Unit tests validate score ranges, weight validation, deterministic calculations, missing-data handling, and the total score formula.

### FR09 — Dashboard and review
Provide a usable, role-protected Django workflow:
1. Applicants create/use an applicant account, view illustrative open jobs, and submit an application with a CV.
2. HR users create/manage illustrative job profiles and review applications for each job.
3. HR users view extraction status and a sortable relevance ranking with component scores, matched evidence, missing/uncertain evidence, and processing status.
4. HR users inspect evidence and manually update application status; the system does not automatically reject, shortlist, or select applicants.
5. Show limitations and the human-review notice, and export permitted result fields to CSV.

Use a stable, non-identifying candidate reference such as `CAND-001` for synthetic records. Do not use a person's name as the primary ranking explanation.

**Acceptance:** A user without programming knowledge can complete the main workflow locally.

### FR10 — CSV export
- Export candidate reference, job reference, method, score components, total relevance score, eligibility evidence status, matched skills, missing/uncertain evidence, and processing status.
- Escape CSV fields correctly.
- Do not include full CV text by default.
- Clearly identify the score configuration and method, either in the export or an accompanying metadata file.
- Do not export unnecessary personal information.

**Acceptance:** Exported CSV opens correctly in common spreadsheet tools and contains no raw CV text by default.

### FR11 — Error handling and observability
- Isolate a single document's failure so the rest of a batch can continue.
- Show understandable errors in the UI.
- Log technical details without logging CV text or sensitive content.
- Record processing time and success/failure status for evaluation.
- Do not expose stack traces to ordinary users; retain developer diagnostics where appropriate.

**Acceptance:** A mixed batch of valid and invalid files completes with clear per-file statuses.

## 8. Scoring and matching design details

Keep the scoring implementation transparent and testable.

### Skills score
Calculate a normalized score based on explicit job skill requirements. Document how required and preferred skills differ. Consider weighting job-required skills more than preferred skills, but do not silently change the formula between runs.

### Qualification score
Compare explicitly specified, job-related qualification requirements with evidence extracted from the CV. Do not assume equivalence between qualifications unless the mapping is documented. “Not found” means the parser did not locate evidence; it does not prove the candidate is unqualified.

### Experience score
Use only explicit, job-related experience evidence. Do not infer age from graduation dates or career history. Do not reward unexplained proxies. If reliable duration extraction is not implemented, use a transparent evidence-based rule rather than pretending to calculate exact years.

### Similarity score
Use TF-IDF and cosine similarity. Explain that lexical similarity can miss synonyms and contextual meaning. Cosine similarity may be transformed to a 0–100 scale for display, but document the transformation and ensure it is consistent. Do not assume all raw similarity values have the same interpretation across different jobs or corpora.

### Explanations
Every result should explain:
- Which specified requirements were matched.
- The text evidence supporting matches, where practical.
- Which requirements were not found.
- Which fields could not be extracted reliably.
- How each score component contributed to the total.
- Which scoring configuration and matching method were used.

Never generate explanations that assert facts absent from the document.

## 9. Synthetic dataset and ground-truth labels

Default dataset plan:
- Begin with **150 fictional resumes** and **3 illustrative job descriptions**.
- If time and development capacity permit, expand to **300 resumes** and **5 job descriptions**.
- These are practical project targets, not statistically established sample-size requirements.
- Possible illustrative roles: IT Support Officer, Data Analyst, and Customer Service Officer. Do not imply these are current or official Jaiz Bank vacancies.
- Include highly relevant, partially relevant, and not relevant CVs, diverse wording, synonyms, varied CV structures, missing fields, and some malformed or unreadable files for robustness testing.
- Ensure all generated names and personal details are fictional and not based on real applicants.

### Labeling procedure
1. Write the relevance rubric before looking at system rankings.
2. Label candidate-job pairs using explicit job-related criteria.
3. Use at least three relevance levels: `highly relevant`, `partially relevant`, and `not relevant`.
4. Keep the reference labels independent of the proposed system's scores.
5. If feasible, ask a second reviewer to independently label a subset and document disagreements.
6. Store the label, job reference, candidate reference, rubric version, and reviewer identifier or anonymous reviewer code.
7. Do not silently change labels to make system results look better.

Keep dataset generation deterministic with a fixed random seed where randomness is used. Provide a data dictionary and a documented regeneration command. Avoid relying on random text that makes the test set unrealistic or labels ambiguous.

## 10. Experimental evaluation protocol

Implement evaluation as a repeatable command or module, separate from the UI. Save machine-generated results in a clearly documented output directory, but do not commit generated results if they contain sensitive information.

Compare:
- **Baseline:** basic keyword matching.
- **Proposed:** structured criteria plus TF-IDF/cosine similarity and weighted ranking.

Use the same labelled candidate-job pairs for both methods.

### Ranking metrics
Implement and document:
- Precision@5 and Precision@10.
- Recall@5 and Recall@10.
- NDCG@K, with the relevance-grade mapping stated explicitly.

If a job has fewer than K candidates, define and document the denominator convention. Handle ties consistently and reproducibly. Report metrics per job as well as aggregate metrics where meaningful. Do not use accuracy alone for a ranking task.

### Extraction metrics
On a manually labelled subset, calculate precision, recall, and F1 for skill extraction. Define what counts as a true positive, false positive, and false negative. Do not treat automatically generated labels as independent ground truth.

### Operational metrics
Measure:
- Total batch processing time.
- Median and mean processing time per document.
- Number and proportion of successfully processed documents.
- Number and proportion of extraction failures.
- Skill-extraction errors on the labelled subset.
- Ranking metrics for each method.

Record the test environment: operating system, Python version, CPU/RAM if known, dependency versions, dataset size, and run configuration. Do not invent machine specifications.

### Robustness tests
Include controlled cases for:
- Equivalent CV content with different formatting.
- Synonymous skill wording.
- Missing or ambiguous evidence.
- Empty and unreadable documents.
- Irrelevant personal details added to an otherwise identical CV.
- Repeated skill mentions.
- Different document order and batch order.
- Empty or very short job descriptions.

Adding irrelevant personal details must not change the ranking score. If the system changes scores due to names or other irrelevant fields, treat it as a defect and investigate.

### Weight sensitivity
Run at least a small sensitivity experiment with alternative documented weights. Compare changes in scores and ranking order. Do not select weights solely because they make the proposed method outperform the baseline.

### Reporting rules
- Compute all values from actual runs.
- Report negative, mixed, or inconclusive findings honestly.
- Distinguish expected behavior, measured behavior, and hypotheses.
- Do not claim statistical significance unless an appropriate test has actually been run and its assumptions are addressed.
- Do not claim real-world recruitment effectiveness from synthetic data.
- Record seeds, commands, configuration, and output paths so results can be reproduced.

## 11. Privacy, security, fairness, and human oversight

Implement safeguards proportionate to a local research prototype.

### Privacy and file handling
- Prefer synthetic CVs.
- Process documents in memory where feasible.
- If temporary files are required, use controlled temporary directories and clean them up reliably.
- Do not retain full CV text by default.
- Do not store uploaded documents permanently unless explicitly requested and justified.
- Do not send CVs to external services.
- Do not log CV content.
- Do not commit CVs, local databases, secrets, or test records with personal data.
- Document any retention behavior and how to clear stored results.

### Application security
- Validate file type and size.
- Use safe temporary-file handling and avoid path traversal.
- Never execute uploaded content.
- Keep dependencies minimal and review security-relevant dependencies.
- Keep secrets out of source control; no secrets should be needed for the local version.
- Use parameterized SQL if SQLite is implemented.
- Handle CSV output safely and consider spreadsheet formula injection for user-controlled strings.
- Show generic errors to users and keep sensitive technical details out of logs.

### Fairness and non-discrimination
- Exclude protected and irrelevant personal attributes from features and explanations.
- Do not use names, photographs, addresses, nationality, religion, sex, age, disability, marital status, or similar attributes to score candidates.
- Avoid features that are merely proxies for protected characteristics.
- Do not treat missing information as a negative fact.
- Test invariance to irrelevant personal details.
- Document the limitations of synthetic fairness tests; they do not prove real-world fairness.
- Keep criteria job-related and visible to the reviewer.

### Human oversight
Display a clear notice such as:

> This prototype provides decision-support information only. Scores measure relevance to the supplied job criteria under the displayed method; they are not probabilities of job performance. Extraction may be incomplete or incorrect. Review the source CV and evidence before making any recruitment decision.

The application must not automatically reject applicants or make a hiring decision.

### Research and legal references
The project documentation should discuss the Nigeria Data Protection Act 2023 and the NIST AI Risk Management Framework as relevant references. Verify official sources and the current text before making legal or technical claims in the dissertation. Describe safeguards as design measures, not proof of legal compliance or certification.

## 12. Testing requirements

Use pytest. At minimum, provide tests for:

- PDF and DOCX text extraction.
- Empty, corrupt, encrypted (where detectable), oversized, and unsupported files.
- Preservation of technical terms during preprocessing.
- Skill phrase boundaries and aliases.
- Empty input and missing evidence.
- Eligibility rules and human-review statuses.
- TF-IDF/cosine behavior for identical, unrelated, and empty text.
- Score normalization and weight validation.
- Deterministic ordering and tie handling.
- Ranking metrics with known small examples.
- Extraction precision/recall/F1 with known labels.
- CSV export escaping and omission of full CV text.
- Privacy-conscious logging.
- Irrelevant-detail invariance.
- A mixed batch where one failure does not stop successful documents.

Use small fixtures that are fictional and safe to commit. Tests must not require internet access. Mock optional external/model calls rather than depending on them.

Before reporting completion, run:
```bash
python -m pytest -q
```
Also run the application or an appropriate smoke test. Report the actual command output and any tests that could not be run.

## 13. Implementation milestones

Complete milestones in order. Do not build the entire application in one unreviewed code dump.

### Week 1 — Portal foundation (complete)
- Establish Django, the local environment, custom applicant/HR roles, login/logout, and role-protected dashboards.
- Document the synthetic-only, local research boundary.
- Verify access control and local startup.

**Acceptance:** The app starts locally, and tests verify role-protected portal routes.

### Week 2 — Illustrative jobs and browsing (current)
- Add persistent illustrative job posts with description, required/preferred skills, qualifications, experience criteria, separate mandatory criteria, open/closed status, and HR ownership.
- Let HR users create, edit, open, and close job posts.
- Let applicant users browse open posts and inspect their details; closed posts must not be visible through applicant routes.
- Keep all posts clearly labelled as illustrative and do not add application submission or CV uploads yet.
- Add tests for role access, job visibility, and open/closed behavior.

**Acceptance:** HR can manage illustrative job posts; applicant users can view open jobs only; permissions and visibility are tested.

### Week 3 — Applicant registration and applications (complete)
- Add applicant self-registration and application submission for open illustrative jobs.
- Prevent duplicate applications to the same job unless a documented rule allows them.
- Add upload validation for PDF/DOCX, size, and basic document structure; require synthetic-CV confirmation and do not use live applicant data.
- Store uploaded files only in local ignored media storage, use randomized names, prevent public media serving, and remove files when application records are deleted.
- Add application status records without automatic rejection or selection.

**Acceptance:** A synthetic applicant can register and submit one valid PDF/DOCX application to an open illustrative job; invalid files and duplicates fail clearly; no automatic rejection or selection occurs.

### Week 4 — Document parsing and evidence extraction (complete)
- Implement PDF/DOCX validation and extraction with per-document status and errors.
- Add editable skill/qualification phrase dictionaries and evidence snippets.
- Keep extraction uncertainty and missing evidence explicit; never store full extracted CV text by default.
- Detect unsupported, malformed, encrypted, empty, oversized, and scanned PDF documents; state that OCR is not supported.

**Acceptance:** Valid and invalid synthetic fixtures are handled safely, extracted evidence is inspectable, and processing failures remain separate from application status.

### Week 5 — Matching, scoring, and HR review (complete)
- Implement keyword baseline and TF-IDF/cosine matching.
- Implement configurable weighted scoring, stable per-job ordering, explanations, and manual HR status updates.
- Add evidence detail views and CSV export without raw CV text by default.

**Acceptance:** HR can inspect comparable method results and evidence for the same synthetic applications; no automated hiring decision is made.

### Week 6 — Synthetic dataset and independent labels (current)
- Create deterministic fictional CVs and illustrative job profiles.
- Define the relevance rubric before inspecting rankings and keep labels separate from system scores.
- Document dataset schema, seed, and regeneration procedure.

**Acceptance:** The synthetic dataset and independent labels can be regenerated and inspected.

### Week 7 — Evaluation and robustness
- Implement ranking, extraction, timing, failure, and weight-sensitivity metrics.
- Compare methods on the same labelled pairs.
- Test order stability, synonym handling, missing/ambiguous evidence, and irrelevant-detail invariance.

**Acceptance:** A documented command reproduces measured results without fabricated claims.

### Week 8 — Quality, documentation, and readiness review
- Run all tests and local end-to-end checks; review upload handling, access controls, retention, logging, CSV safety, and dependencies.
- Complete setup, architecture, data dictionary, evaluation, and limitations documentation.
- Record known gaps and measured outcomes. Keep deployment and real-applicant testing out of scope unless separately authorized and reviewed.

**Acceptance:** A new developer can run the local prototype and reproduce the evaluation; limitations and safeguards are clear.

## 14. User interface expectations

Keep the interface clean, accessible, and straightforward. Suggested sections:
- **Applicant portal:** illustrative job listings, job details, application form, upload constraints, and synthetic-data notice.
- **HR portal:** job management, per-job application review, evidence-based ranking, component breakdown, processing status, and manual application-status updates.
- **Candidate evidence:** matched criteria, supporting snippets, not-found evidence, uncertainty, and extraction warnings.
- **Evaluation:** controlled baseline comparison, metrics, and downloadable results.
- **About / Ethics:** synthetic-data policy, human-review notice, safeguards, and known limitations.

Avoid decorative complexity. Do not use unexplained red/green labels that imply a person is good or bad. Prefer neutral statuses and evidence-oriented language.

## 15. Documentation deliverables

Maintain:
- `README.md`: project overview, features, requirements, setup, run instructions, tests, evaluation command, limitations, and non-production disclaimer.
- `docs/architecture.md`: components, data flow, module responsibilities, and design decisions.
- `docs/evaluation_protocol.md`: dataset, labels, methods, metrics, seeds, environment, and reproduction commands.
- `docs/data_dictionary.md`: field definitions and allowed values.
- `docs/limitations_and_ethics.md`: synthetic-data limits, parsing errors, fairness, privacy, human oversight, and legal-reference caveat.
- `AGENTS.md`: this master build specification.

For dissertation support, keep implementation facts and research claims separate. Do not invent citations, papers, author details, results, or Jaiz Bank facts. Use verifiable academic and official sources and format references in APA 7th edition when asked.

## 16. Definition of done

The project is not complete merely because the portal opens. It is complete for the planned prototype only when:

- PDF and DOCX parsing work with explicit failure handling.
- Job profiles and requirements can be defined.
- Skills and other evidence are extracted with documented limitations.
- Both keyword baseline and proposed matching method work.
- Scores are deterministic, interpretable, configurable, and tested.
- Missing evidence and mandatory-rule outcomes are not treated as automatic rejection.
- Candidate results include explanations and uncertainty.
- CSV export works and excludes full CV text by default.
- Synthetic data and independent relevance labels are documented.
- Ranking, extraction, operational, and robustness evaluations are reproducible.
- Actual tests and experiment outcomes are recorded without fabrication.
- Privacy, fairness, security, and human oversight safeguards are documented.
- Setup and usage instructions work on a local machine.
- Known limitations are plainly stated.

## 17. Current implementation checkpoint

- Week 1 portal foundation: complete.
- Week 2 illustrative job management and open-job browsing: complete.
- Week 3 applicant registration and application submission: complete.
- Week 4 document parsing and evidence extraction: complete.
- Week 5 matching, scoring, and HR review: complete.
- Week 6 synthetic dataset and independent labels: current implementation slice.
- Remaining weeks: follow the sequence in Section 13; do not implement later-week features early without explicit approval.
- Use synthetic data only and do not deploy or screen live applicants in this project phase.
