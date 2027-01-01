# Pharmaceutical ETL and Clinical Data Quality

## Project overview

An independent pharmaceutical data engineering project
demonstrating reproducible processing, validation and
curation of pharmacokinetic datasets.

The project uses Theophylline and Phenobarbital data
to demonstrate scientific data management, relational
database design and automated quality control.

## Scientific objectives

- Preserve source data integrity and provenance.
- Identify questionable pharmacokinetic observations.
- Distinguish dosing events from concentration measurements.
- Normalize clinical records into relational tables.
- Generate subject-level pharmacokinetic summaries.
- Support reproducible execution across environments.

## Pipeline architecture

```mermaid
flowchart TD
    A[Theophylline CSV] --> B[Data ingestion]
    B --> C[Integrity verification]
    C --> D[SQL validation]
    D --> E[Scientific review queue]

    F[Phenobarbital CSV] --> G[Clinical event classification]
    G --> H[Data normalization]
    H --> I[SQLite relational database]
    I --> J[Subject-level PK summary]

    E --> K[Quality reports]
    J --> L[Curated scientific outputs]

    K --> M[Automated verification]
    L --> M
```

## Technology stack

| Technology | Application |
|---|---|
| Python | Pipeline development and automation |
| pandas | Scientific data transformation |
| SQL | Validation and data querying |
| SQLite | Relational data storage |
| SHA-256 | Source file fingerprinting |
| pytest | Automated software testing |
| Docker | Containerized execution |
| Docker Compose | Reusable execution configuration |
| GitHub Actions | Continuous integration workflow |

## Scientific results

### Theophylline data validation

| Metric | Result |
|---|---:|
| Total observations | 132 |
| Flagged observations | 3 |
| Unflagged observations | 129 |
| Quality rule pass rate | 97.73% |

Three positive baseline concentrations were flagged
for scientific review. These observations were identified
as review queries rather than automatically classified
as erroneous measurements.

### Phenobarbital event processing

| Metric | Result |
|---|---:|
| Unique subjects | 59 |
| Clinical events | 744 |
| Dosing events | 589 |
| Concentration measurements | 155 |
| Ambiguous events | 0 |
| Foreign key violations | 0 |

## Relational database design

```mermaid
erDiagram
    SUBJECTS ||--o{ DOSING_EVENTS : receives
    SUBJECTS ||--o{ PK_MEASUREMENTS : provides
```

The relational structure separates subject information,
drug administration events and pharmacokinetic
measurements to support downstream analysis.

## Pipeline execution

### Prerequisites

- Docker with Docker Compose
- Git
- Both source datasets in data/raw

### Build the container

```bash
docker compose build
```

### Execute the pipeline

```bash
docker compose run --rm pharma-etl
```

## Output structure

| Directory | Contents |
|---|---|
| docker_output/processed | Intermediate data and databases |
| docker_output/curated | Analysis-ready relational datasets |
| docker_output/reports | QC reports and PK summaries |
| docker_output/logs | Execution and validation records |

## Quality assurance

- Eight automated tests passed during local Docker execution.
- All 14 generated output files were nonempty.
- Referential integrity checks passed.
- Three curated CSV datasets matched across local
  Windows and Docker Linux execution after line-ending
  normalization.
- Source data was mounted read-only during Docker execution.

## Continuous integration

The GitHub Actions workflow is configured to build the
container, execute the pipeline and verify expected
scientific output counts.

## Limitations

The validation rules demonstrate selected data quality
checks and require scientific interpretation.

Observed maximum concentrations are based on available
sampling times and may differ from true peak exposure.

This independent portfolio project does not establish
GxP validation or regulatory compliance.

## Author

Jitendra Singh, Ph.D., MBA
