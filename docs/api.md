# Code map

## `src/run_experiment.py`

The experiment. Configuration at the top: Ollama URL (localhost), model list, temperature/seed/context, the eight categories, severities, the output JSON Schema and the system prompt. Then: environment metadata collection; IoC normalization (de-obfuscation) and hallucination check; the deterministic regex + keyword baseline (bilingual keywords, so it works on the English texts here and on the original Portuguese); local inference via Ollama with JSON Schema output; consolidated metrics; and the main run, which evaluates the baseline first and then each reachable SLM, writing `results/results.json`.

## `src/process_evaluation.py`

Builds the gold standard from questionnaire answers. IoC normalization and extraction from free-text answers; Fleiss' kappa, Krippendorff's alpha (nominal and ordinal) and mean pairwise Cohen's kappa; qualified-majority and majority-vote resolution with optional adjudications; export of the gold-standard JSON (ground truth plus aggregated vote counts) and the agreement CSV.

## Data and results

- `data/stimuli.json` — 20 synthetic notifications with channel, original language and scenario.
- `data/gold_standard.json` — ground truth plus aggregated, anonymized specialist vote counts.
- `data/adjudications.json` — four documented tie-breaks.
- `data/agreement.csv` — inter-rater agreement per variable.
- `results/results.json` — slim environment info, hyperparameters, English system prompt and schema, metrics and 20 predictions per model.
- `results/summary.md` — compact comparative table.
- `examples/answers_example.csv` — tiny synthetic answers file in the expected questionnaire format.
