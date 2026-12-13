# Usage

Requires Python 3.10+ and, for the SLM part, a local [Ollama](https://ollama.com) server.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

ollama pull qwen2.5:7b
ollama pull llama3.1:8b
ollama pull phi3.5

python3 src/run_experiment.py
```

Run from the repository root. The baseline runs without Ollama; models that cannot be reached are skipped with a warning. Results are written to `results/results.json`, and a comparative summary is printed.

## Rebuilding the gold standard

The raw questionnaire answers are not published (only aggregated, anonymized vote counts). `examples/answers_example.csv` shows the expected input format with tiny synthetic data:

```bash
python3 src/process_evaluation.py \
    --csv examples/answers_example.csv \
    --metadata data/stimuli.json \
    --adjudications data/adjudications.json \
    --output-json /tmp/gold_standard.json \
    --output-csv /tmp/agreement.csv
```

With a real answers export (one row per rater, columns `[INC-001] Is this an incident...?` etc.), the same command regenerates the gold standard and the agreement table.
