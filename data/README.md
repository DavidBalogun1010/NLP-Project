# Data Policy

Use fictional, synthetic records only in this project phase. Do not place real applicant CVs or personal data in this directory. Synthetic fixtures and evaluation labels will be added in later milestones and documented separately.

Uploaded demonstration CVs are stored outside this directory under the ignored local `media/resumes/` path and are not committed. Delete an application through Django Admin to remove its uploaded file; deleting an applicant account also cascades its application records and triggers file cleanup.

Extracted full-document text is not persisted. Structured job-criterion statuses and short evidence snippets are stored with each application so HR can inspect what the parser found. Scanned PDFs produce an explicit OCR-not-supported error; no text is invented.