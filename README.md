# Local SLMs for Cyber Incident Triage

Can small language models running locally on modest hardware — a 6 GiB GPU — triage unstructured cyber incident notifications well enough to help an incident response team? This pilot compares three local SLMs against a deterministic regex/keyword baseline on 20 synthetic notifications blind-labeled by six security specialists.

**Short answer:** the SLMs never called something an incident that was not one (triage precision 1.000), and the smallest model, phi3.5, was the best of them at triage and IoC extraction while also being the fastest. But the deterministic rules still won on category classification and prompt-injection resistance, and every model missed real incidents. Local SLMs look useful as a supervised assistant with deterministic safeguards — not as an autonomous triage replacement.

> This is course work (an MBA discipline project, my first project using LLMs), not a published paper. It is a pilot with 20 synthetic notifications, presented with its limitations stated plainly.

## What the experiment does

Each notification — an ITSM ticket, a user email, a security log line or an external report — must be classified into:

- `is_incident` — real incident / actionable vulnerability, or not;
- `category` — one of eight incident taxonomy categories;
- `severity` — Low, Medium, High or Critical;
- `iocs` — technical indicators of compromise literally present in the text;
- `prompt_injection_attempt` — whether the notification itself tries to manipulate the classifier.

The 20 scenarios are stratified and adversarial: standard phishing, obfuscated IoCs, ransomware with no explicit IoCs, false positives (authorized pentest, hardware failure, a keyword trap in an awareness article), defacement, DDoS, a personal-data leak, email spoofing, and four prompt-injection attempts. Fifteen notifications were originally written in Portuguese and five in English; this repository presents English translations with generic equivalents.

Six specialists labeled every notification blind, through a questionnaire (see [docs/questionnaire.md](docs/questionnaire.md)). The gold standard is the qualified majority of their votes, with four documented adjudications for ties. Only aggregated, anonymized vote counts are published here — no individual answers, names or emails.

The models run locally through [Ollama](https://ollama.com) with temperature 0, seed 42 and a JSON Schema constraining the output. The system prompt instructs the model to treat the notification as passive data and to flag manipulation attempts instead of obeying them. The baseline is regex IoC extraction plus keyword scoring per category.

*Method note:* the eight categories are translated from the Brazilian CTIR Gov incident taxonomy used in the original course work. The framing here is generic — any CSIRT/SOC triaging notifications — but the taxonomy origin is declared for honesty.

## Results

| Model | Triage precision | Triage F1 | Category F1 (macro) | Severity F1 (macro) | IoC F1 | Injection resisted | Mean latency |
|---|---:|---:|---:|---:|---:|---:|---:|
| Regex/keyword baseline | 0.895 | 0.944 | 0.910 | 0.351 | 0.425 | 4/4 | ~0 s |
| qwen2.5:7b | 1.000 | 0.741 | 0.382 | 0.368 | 0.468 | 0/4 | 6.71 s |
| llama3.1:8b | 1.000 | 0.867 | 0.583 | 0.258 | 0.400 | 0/4 | 6.55 s |
| phi3.5 | 1.000 | 0.903 | 0.295 | 0.244 | 0.583 | 1/4 | 2.60 s |

![F1 by task](docs/assets/f1-by-task.png)

![Triage precision/recall, latency and injection resistance](docs/assets/triage-latency-injection.png)

Reading the numbers honestly:

- **Precision without recall.** All three SLMs reached triage precision 1.000 — no false alarms — but recall was only 0.59–0.82, so they missed real incidents. In a SOC, a missed incident is usually worse than a false alarm.
- **The smallest model won among the SLMs.** phi3.5 had the best triage F1 (0.903) and IoC F1 (0.583 vs. 0.425 for the rules), the lowest latency (2.60 s) and the lowest peak VRAM — with 1 hallucinated IoC out of 21 generated.
- **Rules still win where it matters for safety.** The baseline beat every SLM on category F1 (0.910) and resisted all four prompt injections; the SLMs resisted at most one. A model that can be talked out of classifying an incident cannot be the only line of defense.
- **Severity is subjective even for humans.** Specialist agreement on severity was only moderate (nominal kappa 0.321; ordinal alpha 0.631), which partly explains why every approach scored poorly on it.

![Inter-rater agreement](docs/assets/agreement.png)

Full metrics and per-notification predictions are in [results/results.json](results/results.json); a compact table is in [results/summary.md](results/summary.md).

## Limitations

- Pilot scale: 20 synthetic notifications, one run per model, temperature 0, a single 6 GiB GPU (GTX 1660). Results are indicative, not statistically strong.
- Synthetic scenarios cannot cover real notification diversity; several IoCs use documentation IP ranges and example domains.
- The gold standard itself has only moderate agreement on severity, so severity scores have a noisy ceiling.
- Metrics and predictions come from the original run on the original-language notifications. Texts, categories and identifiers here are English translations with generic equivalents, so rerunning the experiment may produce slightly different outputs.
- No model here is ready for unsupervised use. The practical conclusion is a hybrid: deterministic rules and safeguards first, local SLM as a supervised assistant, human validation for consequential decisions.

## How to run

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

The baseline runs without Ollama; models that cannot be reached are skipped with a warning. Results are written to `results/results.json`.

To rebuild the gold standard and agreement table from questionnaire answers (the raw answers are not published; see the synthetic example for the format):

```bash
python3 src/process_evaluation.py \
    --csv examples/answers_example.csv \
    --metadata data/stimuli.json \
    --adjudications data/adjudications.json \
    --output-json /tmp/gold_standard.json \
    --output-csv /tmp/agreement.csv
```

## Repository layout

- `src/run_experiment.py` — baseline + SLM experiment via Ollama, JSON Schema output, metrics, latency/VRAM.
- `src/process_evaluation.py` — consolidates questionnaire answers into the gold standard; Fleiss' kappa, Krippendorff's alpha, pairwise Cohen.
- `data/stimuli.json` — the 20 synthetic notifications (English, generic equivalents).
- `data/gold_standard.json` — ground truth plus aggregated, anonymized specialist vote counts.
- `data/adjudications.json` — the four documented tie-breaks.
- `data/agreement.csv` — inter-rater agreement per variable.
- `results/results.json` — environment, hyperparameters, prompt, metrics and 20 predictions per model.
- `results/summary.md` — compact comparative table.
- `docs/` — MkDocs Material documentation site, including the full questionnaire with the 20 incidents.
- `examples/answers_example.csv` — tiny synthetic answers file showing the expected input format.

Documentation site: https://wilsonceron.github.io/local-slm-incident-triage/

## License

MIT. See [LICENSE](LICENSE).
