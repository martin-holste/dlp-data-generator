# DLP Dataset Creator - Implementation

## Overview

Generates synthetic DLP test documents with exact token-level annotations for entity extraction validation. Produces 275 documents (25 per category) across 11 categories covering PII, PHI, PCI, SOX/GLBA, and country-specific regulations.

## Architecture

### Core Pipeline
1. **Scene Builder** (`src/scene_builder.py`) - Generates 275 scene YAML files defining personas, contexts, and entity requirements
2. **Scene Loader** (`src/scene_loader.py`) - Loads and validates scene YAML into Pydantic models
3. **Entity Factories** (`src/entities/`) - Generate format-compliant synthetic data (Luhn-valid cards, valid SSNs, etc.)
4. **Format Templates** (`src/formats/`) - Structure text as emails, CSVs, memos, clinical notes, etc.
5. **AnnotatedBuilder** (`src/annotated_builder.py`) - Builds text while tracking exact character positions of every entity
6. **Document Generators** (`src/generators/`) - Orchestrate entity generation + format templating per category
7. **Main** (`src/main.py`) - Orchestrates everything, validates annotations, writes output

### Key Design Decisions
- **AnnotatedBuilder pattern**: All text is built incrementally. `add_text()` for non-sensitive content, `add_entity()` for sensitive data with position tracking. This guarantees `text[start:end] == value` for every annotation.
- **Binary format handling**: `.docx` and `.xlsx` files get a companion `_extracted.txt` with the text representation. Annotations reference positions in the extracted text, mirroring how DLP engines work.
- **Scene-driven generation**: Scenes define realistic data leakage narratives. Each scene specifies which entities to include, ensuring diverse but controlled coverage.

## Categories
| Category | Regulations | Key Entity Types |
|----------|------------|------------------|
| general_pii | GDPR, CCPA | Names, emails, phones, addresses, DOB |
| us_pii | CCPA, GLBA | SSN, EIN, ITIN, driver's license |
| uk_pii | UK_GDPR, DPA_2018 | NINO, NHS number, UK passport |
| france_pii | GDPR, CNIL | NIR/INSEE, CNI, French passport |
| germany_pii | GDPR, BDSG | Personalausweis, Steuer-ID |
| japan_pii | APPI, MY_NUMBER_ACT | My Number, Japanese passport |
| china_pii | PIPL, CSL | Resident ID, Chinese passport |
| india_pii | IT_ACT, DPDP | Aadhaar, PAN, Voter ID |
| phi | HIPAA, HITECH | MRN, NPI, ICD-10, prescriptions |
| sox_glba | SOX, GLBA | Bank accounts, routing numbers, SWIFT |
| pci | PCI_DSS | Credit cards (Luhn-valid), CVV |

## Running

```bash
docker compose up
```

Output goes to `output/` with each category in its own subdirectory. Each document has a companion `_meta.json` with annotations.

## Validation

The generator validates annotations at generation time: for every annotation, it checks that `text[start:end] == annotation.value`. Errors are reported in the console output and in `output/summary.json`.
