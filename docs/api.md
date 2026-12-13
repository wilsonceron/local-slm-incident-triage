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


### `extract_iocs_from_answer(cell: Any)`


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


### `process_form(csv_path: str, metadados_path: Optional[str]=None, adjudicacoes_path: Optional[str]=None, output_json: str='dataset_gold_standard.json', output_csv: str='tabela_concordancia.csv')`


## `src/run_experiment.py`

Automated cyber incident triage experiment: local small language models
(SLMs via Ollama) vs. a deterministic regex + keyword baseline.

Run from the repository root:  python3 src/run_experiment.py
Requires a local Ollama server with the models in SLM_MODELS pulled.
The baseline runs without Ollama; unavailable models are skipped.


### `build_user_prompt(notification_text: str)`


### `collect_hardware_info()`


### `normalize_ioc(token: str)`


### `normalized_text_for_search(text: str)`


### `is_hallucinated_ioc(ioc_raw: str, texto_original: str)`


### `run_baseline(text: str)`


### `query_ollama_slm(model: str, notification_text: str)`


### `used_vram_mb()`


### `evaluate_runs(dataset: List[Dict[str, Any]], resultados_modelo: List[Dict[str, Any]])`


### `main()`
