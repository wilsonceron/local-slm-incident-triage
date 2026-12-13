# Local SLMs for Cyber Incident Triage

Can small language models running locally on modest hardware — a 6 GiB GPU — triage unstructured cyber incident notifications well enough to help an incident response team? This pilot compares three local SLMs against a deterministic regex/keyword baseline on 20 synthetic notifications blind-labeled by six security specialists.

**Short answer:** the SLMs never called something an incident that was not one (triage precision 1.000), and the smallest model, phi3.5, was the best of them at triage and IoC extraction while also being the fastest. But the deterministic rules still won on category classification and prompt-injection resistance, and every model missed real incidents. Local SLMs look useful as a supervised assistant with deterministic safeguards — not as an autonomous triage replacement.

> This is course work (an MBA discipline project, the author's first project using LLMs), not a published paper. It is a pilot with 20 synthetic notifications, presented with its limitations stated plainly.

- [Method](method.md) — dataset, questionnaire, gold standard, models and baseline.
- [Results](results.md) — metrics, charts and an honest reading of the numbers.
- [Questionnaire](questionnaire.md) — the five questions and the 20 synthetic incidents, in English.
- [Usage](usage.md) — how to run the experiment and rebuild the gold standard.
- [Code map](api.md) — what each file does.
