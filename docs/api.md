# Code reference

Functions of the experiment code, generated from the source
docstrings and signatures.


## `src/process_evaluation.py`

Reproducible pipeline for inter-rater agreement
(Fleiss' kappa, Krippendorff's alpha nominal/ordinal and pairwise Cohen)
and automatic generation of the gold-standard JSON from questionnaire
answers in CSV.

Usage:
    python3 src/process_evaluation.py         --csv answers.csv         --metadata data/stimuli.json         --adjudications data/adjudications.json         --output-json data/gold_standard.json         --output-csv data/agreement.csv

The answers CSV is the raw questionnaire export (one row per rater). It is
not included in this repository: only aggregated, anonymized vote counts
are published. See examples/answers_example.csv for the expected format.


### `normalize_ioc(token: str)`

De-obfuscates an indicator (hxxp, [.] and similar) and lowercases it for comparison.


### `extract_iocs_from_answer(cell: Any)`

Splits a free-text questionnaire answer into a sorted list of indicators, dropping empty and "none" entries.


### `fleiss_kappa(matrix: List[List[str]])`

Fleiss' kappa for N items and m raters.


### `krippendorff_alpha(matrix: List[List[str]], level: str='nominal', ordinal_map: Optional[Dict[str, int]]=None)`

Krippendorff's alpha (nominal or ordinal) for N items x m raters.
Exact implementation following Krippendorff (2011).


### `mean_pairwise_cohen_kappa(matrix: List[List[str]])`

Mean Cohen's kappa over all m*(m-1)/2 rater pairs.


### `qualified_majority(matrix: List[List[str]])`

Return (items_with_majority, total_items, percent).


### `resolve_majority_vote(votes: List[str], tie_break: Optional[str]=None)`

Returns the winning label from specialist votes, flagging ties and applying an optional adjudication.


### `process_form(csv_path: str, metadados_path: Optional[str]=None, adjudicacoes_path: Optional[str]=None, output_json: str='dataset_gold_standard.json', output_csv: str='tabela_concordancia.csv')`

Builds the gold standard from questionnaire answers: majority votes, agreement metrics, gold-standard JSON and agreement CSV.


## `src/run_experiment.py`

Automated cyber incident triage experiment: local small language models
(SLMs via Ollama) vs. a deterministic regex + keyword baseline.

Run from the repository root:  python3 src/run_experiment.py
Requires a local Ollama server with the models in SLM_MODELS pulled.
The baseline runs without Ollama; unavailable models are skipped.


### `build_user_prompt(notification_text: str)`

Wraps a notification text in the user prompt sent to the local model.


### `collect_hardware_info()`

Collects environment metadata (platform, CPU, memory, GPU) recorded with the results.


### `normalize_ioc(token: str)`

De-obfuscates an indicator (hxxp, [.] and similar) and lowercases it for comparison.


### `normalized_text_for_search(text: str)`

Normalizes text the same way as indicators, so hallucination checks compare like with like.


### `is_hallucinated_ioc(ioc_raw: str, texto_original: str)`

True when an extracted indicator does not appear, raw or normalized, in the original notification.


### `run_baseline(text: str)`

Deterministic regex + keyword baseline: triage decision, category, severity and indicator extraction without any model.


### `query_ollama_slm(model: str, notification_text: str)`

Sends one notification to a local Ollama model with JSON Schema structured output and returns the parsed prediction.


### `used_vram_mb()`

Reports GPU memory currently in use, in megabytes, when available.


### `evaluate_runs(dataset: List[Dict[str, Any]], resultados_modelo: List[Dict[str, Any]])`

Computes consolidated metrics for one system (baseline or model) against the gold standard.


### `main()`

Runs the baseline first, then each reachable local model, and writes the consolidated results.
