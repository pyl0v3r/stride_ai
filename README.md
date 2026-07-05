# StrideAI: Automated AI-Powered Threat Modeling CLI Tool

StrideAI is a high-performance, declarative DevSecOps CLI tool engineered to automate architectural threat modeling and risk calculation. By parsing structured infrastructure layout configurations (`system_design.yaml`), StrideAI orchestrates targeted analysis using advanced Large Language Model (LLM) processing via the Anthropic Claude API to generate compliance-ready threat matrix reports.

---

## Core Capabilities & Engineering Value

* **Declarative Infrastructure Parsing:** Leverages immutable Pydantic parsing models to ingest, validate, and structure complex system designs, data flows, and trust boundaries before inference execution.
* **Isolated Vector Analysis:** Eliminates context dilution and prompt bloat by systematically isolating individual data paths, executing precise, deterministic STRIDE matrix queries.
* **Algorithmic Risk Prioritization:** Features an integrated local DREAD engine that computes risk math programmatically—ranking vulnerabilities across Damage, Reproducibility, Exploitability, Affected Users, and Discoverability parameters.
* **Multi-Format Artifact Output:** Simultaneously compiles developer-friendly Markdown, structured raw JSON logging pools, and industry-standard **SARIF (Static Analysis Results Interchange Format)** logs.

---

## System Architecture & Data Pipeline

The tool executes through a decoupled engineering pipeline designed to maximize performance while minimizing API token usage:

1.  **Ingress Validation:** The CLI layer verifies local system configurations against strict runtime schemas.
2.  **Context Construction:** The system architecture is transformed into a relational graph of components and trust boundaries.
3.  **Inference Routing:** Target vectors are routed safely into the `claude-sonnet-4-6` engine under absolute deterministic variables (`temperature: 0.0`).
4.  **Enrichment & Compilation:** Discovered threats are post-processed locally via DREAD scoring parameters and flushed cleanly to disk.

---

## Live Verification Evidences & Artifacts
Every scan cycle builds live, context-isolated audit deliverables stored directly inside the outputs namespace. Review the fully compiled, programmatic threat model analysis matching our financial application architecture below:

- [View](outputs/financial-portal-threat-model-spec_report.md) Live Threat Model Markdown Report — Executive risk summary table, deep architectural vulnerability breakdowns, and engineering remediation instructions.
- [View](outputs/financial-portal-threat-model-spec_threats.json) Raw JSON Metrics Log — Structured data logs ideal for internal application metrics ingesters or enterprise SIEM platforms.

### Secret Mission: GitHub CI/CD Security Integration

StrideAI compiles native, GitHub-compliant SARIF artifacts. This allows you to integrate this tool straight into your active GitHub Actions automation pipelines.