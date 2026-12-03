# Synthetic evaluation dataset

This directory stores the deterministic synthetic dataset for the Week 6 evaluation milestone.

- `jobs.json`: illustrative job profiles with explicit required and preferred criteria.
- `candidates.json`: synthetic CV summaries used for controlled comparison.
- `labels.json`: independent relevance labels produced from a fixed rubric, separate from system scores.

Regenerate the dataset with:

```powershell
cd "c:\Users\DELL\Desktop\NLP Project"
.\.venv\Scripts\python.exe -c "from evaluation.dataset import regenerate_dataset; regenerate_dataset(); print('synthetic dataset ready')"
```

The dataset is intentionally synthetic and local-only. It is not a live recruitment dataset and must not be used for production hiring decisions.
