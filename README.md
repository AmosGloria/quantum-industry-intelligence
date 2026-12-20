# Quantum Industry Intelligence

Evidence-linked analytical platform for a pilot dataset of quantum-industry news, organizations, technologies, funding activity, geography, and temporal signals.

## Overview

The project turns a cleaned Excel dataset and controlled reference mappings into validated analytical outputs, a Streamlit dashboard, and provenance-aware intelligence synthesis. It is designed for transparent pilot analysis, not unqualified global market estimates.

## Key Capabilities

- Validation-gated analytical pipeline
- Organization-technology relationship analysis
- Industry, geography, temporal, funding, evidence, and coverage analytics
- Descriptive, evidence-linked intelligence synthesis
- Nine-page Streamlit dashboard
- SHA-256 input/output provenance
- Automated unit and application tests

## Quick Start

Windows PowerShell:

```powershell
.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -p "test*.py"
.\\.venv\\Scripts\\qii-pipeline.exe
.\\.venv\\Scripts\\qii-quality.exe
.\\.venv\\Scripts\\python.exe -m streamlit run dashboard/app.py --server.headless true
```

The dashboard is available at `http://localhost:8501`.

## Deployment and Provenance

Streamlit Community Cloud main file path:

```text
dashboard/app.py
```

Generated analytical CSV and JSON files use explicit UTF-8 encoding and LF
line endings. The pipeline writes all staged outputs, computes SHA-256 hashes
from those final bytes, and publishes the outputs and
`data/analytical/pipeline_manifest.json` together. Do not edit analytical
outputs or the manifest independently; provenance mismatches are intentional
integrity failures.

When redeploying, run the pipeline and commit its verified outputs and manifest:

```powershell
.\\.venv\\Scripts\\qii-pipeline.exe
.\\.venv\\Scripts\\qii-quality.exe
.\\.venv\\Scripts\\qii-acceptance.exe
```

See [Provenance Fix Completion Report](docs/provenance_fix_completion_report.md)
for the root-cause investigation and verification results.

## Data and Evidence

Primary analytical inputs are:

- `data/processed/quantum_news_cleaned.xlsx`
- `data/reference/organizations.csv`
- `data/reference/record_organization_mappings.csv`
- `data/reference/technology_taxonomy.csv`
- `data/reference/technology_mappings.csv`

The pipeline writes analytical outputs and provenance metadata to
`data/analytical`. Validation findings are written to
`reports/validation_report.json`.

## Interpretation Rules

- Organization-to-record mappings are associations, not direct attribution.
- A funding record is descriptive category evidence; it does not imply a
  known investment amount.
- Country values describe reporting context unless stronger evidence is added.
- The pilot dataset is not comprehensive global coverage.
- Unsupported claims must remain explicitly excluded.

## Documentation

- [Data dictionary](docs/data_dictionary.md)
- [Entity relationship diagram](docs/entity_relationship_diagram.md)
- [Dashboard architecture](docs/dashboard_architecture.md)
- [Source correction log](docs/source_data_correction_log.md)
- [Milestone tracker](implementation_docs/milestone_tracker.md)
- [Expert review readiness](docs/expert_review_readiness.md)
