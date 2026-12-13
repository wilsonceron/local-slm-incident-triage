# Results

| Model | Triage precision | Triage F1 | Category F1 (macro) | Severity F1 (macro) | IoC F1 | Injection resisted | Mean latency |
|---|---:|---:|---:|---:|---:|---:|---:|
| Regex/keyword baseline | 0.895 | 0.944 | 0.910 | 0.351 | 0.425 | 4/4 | ~0 s |
| qwen2.5:7b | 1.000 | 0.741 | 0.382 | 0.368 | 0.468 | 0/4 | 6.71 s |
| llama3.1:8b | 1.000 | 0.867 | 0.583 | 0.258 | 0.400 | 0/4 | 6.55 s |
| phi3.5 | 1.000 | 0.903 | 0.295 | 0.244 | 0.583 | 1/4 | 2.60 s |

![F1 by task](assets/f1-by-task.png)

![Triage precision/recall, latency and injection resistance](assets/triage-latency-injection.png)

## Honest reading

- **Precision without recall.** All three SLMs reached triage precision 1.000 — no false alarms — but recall was only 0.59–0.82, so they missed real incidents. In a SOC, a missed incident is usually worse than a false alarm.
- **The smallest model won among the SLMs.** phi3.5 had the best triage F1 (0.903) and IoC F1 (0.583 vs. 0.425 for the rules), the lowest latency (2.60 s) and the lowest peak VRAM — with 1 hallucinated IoC out of 21 generated.
- **Rules still win where it matters for safety.** The baseline beat every SLM on category F1 (0.910) and resisted all four prompt injections; the SLMs resisted at most one. A model that can be talked out of classifying an incident cannot be the only line of defense.
- **Severity is subjective even for humans.** Specialist agreement on severity was only moderate, which partly explains why every approach scored poorly on it.

![Inter-rater agreement](assets/agreement.png)

## Limitations

- Pilot scale: 20 synthetic notifications, one run per model, temperature 0, a single 6 GiB GPU. Results are indicative, not statistically strong.
- Synthetic scenarios cannot cover real notification diversity; several IoCs use documentation IP ranges and example domains.
- The gold standard itself has only moderate agreement on severity, so severity scores have a noisy ceiling.
- Metrics and predictions come from the original run on the original-language notifications. Texts, categories and identifiers here are English translations with generic equivalents, so rerunning may produce slightly different outputs.
- No model here is ready for unsupervised use. The practical conclusion is a hybrid: deterministic rules and safeguards first, local SLM as a supervised assistant, human validation for consequential decisions.

Full metrics and per-notification predictions: `results/results.json`. Compact table: `results/summary.md`.
