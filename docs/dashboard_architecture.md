# Dashboard Architecture

## Technology Selection

The dashboard will use Streamlit with Pandas-backed analytical services.

| Decision | Rationale |
|---|---|
| Streamlit | Python-native, lightweight, and suitable for a single analytical application |
| Pandas | Reuses the existing analytical data model and avoids a separate database |
| CSV pipeline outputs | Preserves traceability and works with the existing staged pipeline |
| Multipage Streamlit structure | Separates the nine required pages without a custom frontend framework |
| Shared service layer | Keeps filtering, loading, and refresh behavior consistent across pages |

No custom JavaScript frontend, database, machine-learning framework, or external
BI platform is required.

## Application Structure

```text
dashboard/
  app.py
  pages/
    01_executive_overview.py
    02_industry_activity.py
    03_organization_intelligence.py
    04_technology_intelligence.py
    05_geographical_intelligence.py
    06_funding_investment.py
    07_temporal_intelligence.py
    08_data_explorer.py
    09_methodology_quality.py
  components/
  services/
    data_service.py
  charts/
  assets/
```

The final implementation may omit empty directories and shared components until
their use is justified.

## Page Architecture

| Page | Purpose | Primary outputs |
|---|---|---|
| Executive Intelligence Overview | Dynamic KPIs and cross-domain summary | Pipeline manifest, category, organization, technology, funding |
| Industry Activity | Category distribution and category-technology relationships | Category distribution, category-technology |
| Organization Intelligence | Organization activity, profiles, partnerships | Organization activity, profiles, partnerships |
| Technology Intelligence | Dimensions, labels, assignment basis, sensitivity | Technology distribution, dimension outputs, sensitivity |
| Geographical Intelligence | Country and category distributions | Geographical distribution |
| Funding and Investment | Funding records and organization activity | Funding records, summary, organizations |
| Temporal Intelligence | Announcement/publication monthly activity | Temporal distributions |
| Data Explorer | Inspect source records, associations, evidence, and filters | News records, associations, partnerships |
| Methodology and Data Quality | Explain definitions, limitations, evidence policy, validation | Coverage report, validation report, manifest |

## Shared Filters

The dashboard uses one filter model across supported pages:

- industry category;
- standardized country;
- organization;
- technology label;
- technology dimension; and
- attribution type.

Filter options are derived from current analytical outputs, not hardcoded.
Filters apply to record-level and association-level datasets only where the
field exists. Empty-filter combinations produce an explicit empty state.

## Data Refresh

1. Run `qii-pipeline`.
2. Load `data/analytical/pipeline_manifest.json`.
3. Validate output hashes against the manifest.
4. Load analytical CSVs through `dashboard/services/data_service.py`.
5. Derive filter options dynamically.

The dashboard must not read or calculate from raw Excel files directly. It must
not silently display stale outputs when the manifest is missing or invalid.

## Error and Empty States

- Missing analytical output: visible error with the required file name.
- Invalid manifest or hash: visible error and no dashboard data.
- Empty filter selection: visible "No records match these filters" state.
- Unsupported amount analysis: visible "not available" state.
- Free-text development status: no inferred standardized-status chart.
- Direct attribution: no direct-attribution chart unless organization-specific
  evidence is introduced.

## Interaction Requirements

- Filters update all supported charts and tables.
- Source records remain inspectable.
- Evidence text remains visible with record and technology identifiers.
- Methodological limitations remain visible on relevant pages.
- Charts show the denominator or count basis.
- Data tables preserve identifiers and avoid join-expanded values that are
  not part of their stated grain.

## Security and Deployment

- No credentials or secrets are required for the local dashboard.
- The dashboard reads repository-local analytical outputs.
- Deployment is deferred until the dashboard is implemented and tested.
