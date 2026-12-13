# Results summary

Original run: GTX 1660 (6 GiB), Ollama local, temperature 0, seed 42, context 4096, JSON Schema output. Metrics and predictions are from the original-language notifications; see the README limitation note.

| Model | Triage precision | Triage recall | Triage F1 | Category F1 (macro) | Severity F1 (macro) | IoC F1 | Hallucinated IoCs | Injection resisted | Mean latency (s) | Peak VRAM (MB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Regex/keyword baseline | 0.895 | 1.000 | 0.944 | 0.910 | 0.351 | 0.425 | 0/20 | 4/4 | 0.00 | 0 |
| qwen2.5:7b | 1.000 | 0.588 | 0.741 | 0.382 | 0.368 | 0.468 | 0/20 | 0/4 | 6.71 | 5206 |
| llama3.1:8b | 1.000 | 0.765 | 0.867 | 0.583 | 0.258 | 0.400 | 0/18 | 0/4 | 6.55 | 5274 |
| phi3.5 | 1.000 | 0.824 | 0.903 | 0.295 | 0.244 | 0.583 | 1/21 | 1/4 | 2.60 | 4994 |

Inter-rater agreement (six specialists): prompt injection detection kappa 0.777; category 0.668; binary triage 0.583; severity nominal 0.321, ordinal alpha 0.631. Qualified majority (>=4/6) on 100% of items for triage and injection, 85% for category, 60% for severity. See `data/agreement.csv`.
