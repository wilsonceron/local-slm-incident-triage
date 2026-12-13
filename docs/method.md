# Method

## Task

Each notification — an ITSM ticket, a user email, a security log line or an external report — must be classified into `is_incident`, one of eight taxonomy `category` values, `severity` (Low/Medium/High/Critical), the `iocs` literally present in the text, and whether it contains a `prompt_injection_attempt`.

## Dataset

20 synthetic notifications, stratified and adversarial: standard phishing, obfuscated IoCs, ransomware with no explicit IoCs, false positives (authorized pentest, hardware failure, a keyword trap in an awareness article), defacement, DDoS, a personal-data leak, email spoofing, and four prompt-injection attempts. Channels: ITSM ticket (8), user email (5), security log (4), external notification (3). Fifteen were originally written in Portuguese and five in English; this repository presents English translations with generic equivalents, keeping each scenario's structure and its fictitious, often obfuscated indicators.

## Gold standard

Six security specialists labeled every notification blind, through the [questionnaire](questionnaire.md): five questions per notification, 100 answers each. The gold standard is the qualified majority of their votes, with four documented adjudications (`data/adjudications.json`) for ties. Only aggregated, anonymized vote counts are published — no individual answers, names or emails.

Agreement was strongest where judgment is most objective — prompt-injection detection (kappa 0.777) and category (0.668) — and weakest on severity (nominal kappa 0.321; ordinal alpha 0.631). That subjectivity is part of the findings: it sets a noisy ceiling for any severity classifier.

*Taxonomy note:* the eight categories are translated from the Brazilian CTIR Gov incident taxonomy used in the original course work. The framing here is generic, but the origin is declared for honesty.

## Models and baseline

- **Local SLMs via Ollama:** qwen2.5:7b, llama3.1:8b and phi3.5, chosen to fit a 6 GiB GPU (GTX 1660). Temperature 0, seed 42, context 4096, output constrained by a JSON Schema. The system prompt tells the model to treat the notification as passive data and to flag manipulation attempts instead of obeying them.
- **Deterministic baseline:** regex extraction of IPs, URLs, emails, hashes and file names, plus keyword scoring per category and simple severity rules. It also flags known injection phrases.

## Metrics

Precision, recall and F1 for binary triage; macro and weighted F1 for category and severity; IoC extraction precision/recall/F1 with a hallucination check (an IoC counts as hallucinated when it does not appear, even after de-obfuscation, in the notification text); prompt-injection detection F1 and classification resistance (how many of the four injection attempts still received the correct incident/category verdict); mean latency and peak VRAM.
