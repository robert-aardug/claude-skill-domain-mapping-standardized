# ERP to Odoo 18 Migration Mapping

> **New to the project?** Jump to [Getting Started](#getting-started) for clone, install, and first-run instructions. The numbered sections below are the workflow reference.

## Contents

1. [**Purpose**](#1-purpose) — what this project produces and who drives it.
2. [**Claude Code and skills**](#2-claude-code-and-skills) — the tooling the workflow runs on.
3. [**Pipeline at a glance**](#3-pipeline-at-a-glance) — the three artifact stages a domain batch passes through.
4. [**Project layout**](#4-project-layout) — annotated directory tree.
5. [**Classification system**](#5-classification-system) — the five categories every source field is sorted into.
6. [**Non-negotiable rules**](#6-non-negotiable-rules) — the rules that hold for every mapping.
7. [**Extracting metadata**](#7-extracting-metadata) — how to pull the source and target field lists from each system.
8. [**The four skills**](#8-the-four-skills) — when each skill runs, what it expects, what it produces.
9. [**End-to-end walkthrough**](#9-end-to-end-walkthrough) — one complete domain batch from start to finish.
10. [**Reference material**](#10-reference-material) — the standing defaults the `/map` skill applies.
11. [**Dependency tracking across batches**](#11-dependency-tracking-across-batches) — how cross-domain dependencies are recorded.
12. [**Quality checklist**](#12-quality-checklist) — the full list `/quality-gate` enforces.
13. [**Output specification**](#13-output-specification) — the shape of the final xlsx deliverable.
14. [**Peliqan API endpoints**](#14-peliqan-api-endpoints) — the POST endpoint scripts for ingesting CSV data.

---

## Getting Started

### Prerequisites

- **Python 3.10+** with `pip` on your `PATH`.
- **Claude Code** — Anthropic's agentic CLI. Install via the [official quickstart](https://docs.claude.com/en/docs/claude-code/quickstart).
- **Git**.

### First-time setup

```bash
git clone <this-repo-url>
cd erp-to-odoo-mapping
pip install -r requirements.txt
```

The single Python dependency (`openpyxl`) backs the two delivery scripts. Nothing else needs to be installed.

### Running Claude Code in this project

> **Critical:** Claude Code must be started *from inside the project directory*. `CLAUDE.md`, the skills under `.claude/skills/`, and the environment-check hook all live under this folder. Run `claude` from anywhere else and none of the project-specific behavior loads.

```bash
# from inside the cloned repo:
claude
```

To verify your environment at any time:

```bash
python check_env.py
```

### Your first session

Once the environment check passes, try a natural-language prompt such as:

> "Let's start mapping the Invoicing domain."

Claude will match that intent to the `/new-domain` skill and begin the scoping procedure.

---

## 1. Purpose

This project produces field-level mapping specifications between a source ERP system and Odoo 18 — the blueprint a migration engineer follows when moving data between the two systems. The primary output for each domain batch is a set of **mapping CSVs** in `mappings/data/{domain}/`: one CSV per source-to-Odoo table pair, with every source field classified, every target field identified, and every decision explained in the Notes column. These CSVs are the source of truth — plain text, human-editable, diffable, and version-controllable. An Excel workbook can be generated from them for human review, but the CSVs are the authoritative artifact.

The workflow is **domain-agnostic** and **source-ERP-agnostic**. The process is the same regardless of which ERP system you are migrating from; only the input metadata changes per project. Work proceeds one domain at a time in reviewable batches.

---

## 2. Claude Code and skills

### `CLAUDE.md` — the always-loaded baseline

`CLAUDE.md` is read at the start of every session. It contains the role, the five-category classification system, and the non-negotiable rules that hold for every mapping regardless of domain or source system.

### Skills — phase-specific procedures, loaded on demand

A **skill** is a folder under `.claude/skills/` with a `SKILL.md` file. Skills can be invoked directly (`/map invoicing`) or via natural language ("let's map invoicing"). The four skills are `/new-domain`, `/map`, `/quality-gate`, and `/deliver`.

| Lives in | Loaded | Holds |
|---|---|---|
| `CLAUDE.md` | Every turn | Role, classification system, non-negotiable rules |
| `.claude/skills/new-domain/` | When `/new-domain` is invoked | Domain scoping procedure |
| `.claude/skills/map/` + reference files | When `/map` is invoked | Mapping procedure + standing defaults + worked example |
| `.claude/skills/quality-gate/` | When `/quality-gate` is invoked | Pre-delivery checklist |
| `.claude/skills/deliver/` | When `/deliver` is invoked | Workbook generation procedure |

---

## 3. Pipeline at a glance

```
 Metadata CSVs            Mapping CSVs                  Mapping workbook
 ─────────────            ────────────                  ────────────────
 /metadata/source/   ►    /mappings/data/{domain}/  ►   /mappings/{domain}_mapping.xlsx
 /metadata/odoo/          SourceEntity-OdooModel.csv
 (you provide)            (LLM writes)                  (scripts generate + format)
```

1. **Metadata CSVs** — field catalogues for each source table and each Odoo model in scope. The source CSV has three columns (Name, Type, Description); the Odoo CSV carries Field Name, Field Type, Field Label, Field Help, Model, and Related Model. These are inputs: the LLM reads them but never writes them.
2. **Mapping CSVs** — the source of truth for a domain's mapping. One CSV per source-to-Odoo table pair, written by the LLM during `/map`.
3. **The formatted xlsx** — the deliverable. Generated from the mapping CSVs by two Python scripts (`generate_workbook.py` then `format_workbooks.py`). Never hand-edit the xlsx; if something needs to change, edit the CSV and regenerate.

---

## 4. Project layout

```
erp-to-odoo-mapping/
├── CLAUDE.md                        Always-loaded instructions: role,
│                                    classification system, non-negotiable rules.
│                                    Edit the custom field prefix here before starting.
├── README.md                        This document.
├── requirements.txt                 Python dependency: openpyxl.
├── .claude/
│   ├── settings.json                Claude Code project settings.
│   └── skills/
│       ├── new-domain/SKILL.md      Phase 1: scope a new domain batch.
│       ├── map/
│       │   ├── SKILL.md             Phase 2: field-level classification.
│       │   ├── examples/worked-example.md
│       │   └── reference/           Type conversions, source patterns,
│       │                            Odoo skip patterns.
│       ├── quality-gate/SKILL.md    Phase 3: pre-delivery checklist.
│       └── deliver/
│           ├── SKILL.md             Phase 4: workbook generation.
│           └── spec/output-spec.md
├── metadata/
│   ├── source/                      Source ERP metadata CSVs, one per entity.
│   │                                Use create_source_metadata.py to generate templates.
│   └── odoo/                        Odoo model metadata CSVs, one per model.
├── mappings/
│   ├── data/{domain}/               Mapping CSVs — source of truth per domain.
│   └── {domain}_mapping.xlsx        Generated deliverable per domain.
├── references/
│   └── dependency-tracker.md        Living cross-batch ledger.
├── check_env.py                     Verifies Python deps + project structure.
├── create_source_metadata.py        Creates blank source metadata CSV templates.
├── generate_workbook.py             CSVs → xlsx (sheets + Legend).
└── format_workbooks.py              Applies colors, fonts, borders, freeze panes.
```

---

## 5. Classification system

Every source field gets exactly one category:

| Category | Rule | Example |
|---|---|---|
| **Direct** | Clear semantic equivalence. Map 1:1 with at most a type conversion. | `OrderDate` → `date_order` |
| **Relational** | Maps to an Odoo relational field (`many2one`, `many2many`). Requires a lookup/resolution step. | `CustomerID` → `partner_id` (many2one, res.partner) |
| **Custom** | No native Odoo equivalent. Create a custom field prefixed `x_aa_`. | `DeliveryInstructions` → `x_aa_delivery_instructions` |
| **Derived** | No source field. The Odoo field must be computed, defaulted, or inferred. | `state` ← set based on source status code |
| **Skip** | Denormalized display copy, obsolete field, or system metadata. Not migrated, but noted. | `CustomerName` (derivable from CustomerID) |

---

## 6. Non-negotiable rules

1. **Always preserve the source primary key.** Every source table's primary key maps to `x_aa_source_id` (char) on the target Odoo model, classified as Direct. Needed for reconciliation, re-runs, deduplication, and relationship resolution.
2. **Never override standard Odoo semantics.** If an Odoo field has a well-defined meaning, do not repurpose it. Create a custom field instead.
3. **Prefer native Odoo fields when the semantic match is clear.** Only create `x_aa_` custom fields when there is no clean equivalent.
4. **Custom field naming:** `x_aa_` prefix (change to your company's prefix), then `snake_case`. Example: `InvoicingStartDate` → `x_aa_invoicing_start_date`.
5. **Skip denormalized display fields.** Skip display copies of relational fields but note them in Notes so a reviewer sees they were considered.

---

## 7. Extracting metadata

### 7.1 Source ERP metadata

Each file lives at `/metadata/source/{EntityName}.csv` with three columns:

| Column | Content |
|---|---|
| Name | Technical field name |
| Type | Field type (string, integer, datetime, boolean, etc.) |
| Description | Short description of the field's purpose |

**How to extract it:**

1. Run `python create_source_metadata.py {EntityName}` to generate a blank template.
2. Fill in Name, Type, and Description for each field from your ERP's documentation, data dictionary, or schema export.

If your ERP has a queryable schema (e.g., SQL `INFORMATION_SCHEMA.COLUMNS`), you can export directly and reformat to match the three-column layout.

### 7.2 Odoo 18 metadata

Each file lives at `/metadata/odoo/{model.name}.csv` with at minimum:

| Column | Content |
|---|---|
| Field Name | Technical field name (e.g., `partner_id`) |
| Field Type | Odoo field type (e.g., `many2one`, `char`, `date`) |
| Field Label | Human-readable label |
| Field Help | Tooltip/help text |
| Model | Model name (e.g., `sale.order`) |
| Related Model | For relational fields, the target model |

**How to extract it:**

1. Activate Developer Mode in Odoo Settings.
2. Go to Technical → Database Structure → Fields.
3. Filter by Model Name, select all, export as CSV.

---

## 8. The four skills

### `/new-domain {domain}` — scope a new batch

**When to use:** Starting work on a new functional area.

**What it does:**
1. Researches how the source ERP and Odoo model this domain.
2. Classifies tables as Primary, Secondary, or Tertiary.
3. Agrees on batch scope with you.
4. Tells you which metadata files are needed, reads them once in place.

### `/map {domain}` — field-level mapping

**When to use:** After `/new-domain` and metadata are in place.

**What it does:**
1. Reads metadata CSVs.
2. For each source-to-Odoo table pair: classifies every source field, adds Derived rows, flags dependencies.
3. Applies standing reference patterns (audit fields, display fields, type conversions, Odoo skip patterns).
4. Writes one CSV per table pair to `mappings/data/{domain}/`.
5. Updates `references/dependency-tracker.md`.

### `/quality-gate {domain}` — pre-delivery checklist

**When to use:** After `/map`, before `/deliver`.

Verifies structural correctness, classification completeness, custom field naming, Derived field documentation, and cross-domain dependency tracking.

### `/deliver {domain}` — generate the workbook

**When to use:** After `/quality-gate` passes.

Runs `generate_workbook.py {domain}` then `format_workbooks.py`, producing the formatted `.xlsx` deliverable.

---

## 9. End-to-end walkthrough

### Step 1 — Start the session

Open Claude Code in the project directory. `CLAUDE.md` loads automatically.

### Step 2 — Scope the domain

> "We are going to work on the Invoicing domain."

Claude loads `/new-domain`, researches how both systems model invoicing, proposes a scope (primary and secondary tables), and lists the metadata files needed.

### Step 3 — Extract and place metadata

Follow Section 7 to produce each CSV. When done:

> "Metadata is in place."

Claude reads the files, confirms completeness, creates `mappings/data/invoicing/`, and signals readiness.

### Step 4 — Produce the mapping

> "Go ahead and map."

Claude loads `/map` and works through each table pair. Review as mappings are produced — this is the point to push back on individual classification decisions.

### Step 5 — Verify

> "Run the quality gate."

Claude runs the checklist. Fix any failures, then re-run until everything passes.

### Step 6 — Generate the deliverable

> "Looks good, deliver it."

Claude runs the two scripts and presents a closing summary: key decisions, notable asymmetries, open dependencies, migration order recommendation.

### Step 7 — Close out dependencies

Decide for each pending dependency: map now or defer to a later batch.

---

## 10. Reference material

The `/map` skill loads three reference files automatically:

### Type conversion defaults (`map/reference/type-conversions.md`)

Common source-to-Odoo type conversions (string→char, integer→integer, datetime→datetime, foreign keys→many2one, etc.). Consult when the default mapping is not obvious.

### Common source patterns (`map/reference/source-patterns.md`)

Standing patterns for primary keys, audit fields, denormalized display fields, status/state fields, and computed totals.

### Odoo skip patterns (`map/reference/odoo-skip-patterns.md`)

Skip chatter/activity fields, KPI/analytics fields, portal/website runtime fields, count fields, and display-only fields. Focus on stored, writable, business-meaningful fields.

---

## 11. Dependency tracking across batches

`references/dependency-tracker.md` tracks: completed domains, the dependency chain between them, and pending cross-domain references that still need resolution.

General principles:
1. **Reference/master data before transactional data.** Foundational tables (res.company, res.users, res.currency, uom.uom, account.tax, account.account, account.payment.term) should be mapped early.
2. **Shared dependencies deserve their own batch.** res.partner and product.template are referenced by many domains — give them a dedicated batch.
3. **A pending dependency does not block delivery.** Document it and resolve in a later batch.

---

## 12. Quality checklist

**Structural**
- [ ] CSVs exist in `mappings/data/{domain}/` with correct naming (`SourceEntity-OdooModel.csv`).
- [ ] Each CSV has the standard 8-column header: Source Field, Source Type, Category, Odoo Field, Odoo Type, Odoo Model, Related Model, Notes.
- [ ] Every source field in every in-scope metadata table has a row.

**Classification**
- [ ] Every row has a Category.
- [ ] Every Relational row has Related Model populated and a resolution path in Notes.
- [ ] Every Custom row uses `x_aa_` prefix + snake_case.
- [ ] Every Derived row documents its derivation logic.
- [ ] Every Skip row has a justification.

**Completeness**
- [ ] `x_aa_source_id` present on every target Odoo model.
- [ ] Cross-domain dependencies logged in `references/dependency-tracker.md`.
- [ ] Migration order for the domain's tables is clear.
- [ ] Odoo-side mandatory fields and behavioral flags accounted for.

---

## 13. Output specification

1. **One sheet per source-to-Odoo table mapping**, titled `SourceEntity → OdooModel`.
2. **Eight columns per sheet:** Source Field, Source Type, Category, Odoo Field, Odoo Type, Odoo Model, Related Model, Notes.
3. **Color-coded Category column:** Direct = light blue, Relational = light green, Custom = light yellow, Derived = light red/pink, Skip = grey.
4. **Formatting:** dark-blue header, white bold Arial 10pt, thin bottom borders, Category column bold, frozen header row, auto-filter.
5. **Legend sheet** appended automatically.

---

## 14. Peliqan API endpoints

The `peliqan/` folder contains two skeleton scripts for receiving CSV data via a Peliqan POST endpoint and storing it in the Peliqan data warehouse.

### When to use

Use these when the source ERP cannot push data directly into Odoo and instead sends CSV exports. The Peliqan endpoint receives the CSV, validates it, and stores the raw rows in Peliqan's DW for further processing.

### The two scripts

| Script | Authorization | Use when |
|---|---|---|
| `API-endpoint.py` | JWT token | You are calling the endpoint yourself (internal use) |
| `API-endpoint-w-secret.py` | Public + stored secret key | You share the endpoint with an external party (client, supplier) without sharing your Peliqan JWT token |

### What every request produces in the DW

Each row lands in the target table with these tracking columns added automatically:

| Column | Content |
|---|---|
| `ingest_id` | Unique key per row: `{batch_id}-{row_number padded to 6 digits}` |
| `batch_id` | One UUID per POST request — links all rows from the same file |
| `row_number` | 1-based position within the batch |
| `source_filename` | Value of the `X-File-name` request header (optional) |
| `received_at` | UTC timestamp of when the request arrived |
| `processing_status` | Set to `new` on ingest; update downstream as rows are processed |
| `processing_message` | Empty on ingest; use for error messages in downstream processing |

### What to change per project

Both scripts have a clearly marked configuration block at the top. Change only:

1. `TARGET_SCHEMA` / `TARGET_TABLE` — where in the Peliqan DW the raw data should land
2. `EXPECTED_COLUMNS` — every column name the incoming CSV must have; requests with missing or extra columns are rejected with a 500 error
3. `NUMERICAL_COLUMNS` — columns to convert to numbers (strips commas and whitespace); leave empty if not needed
4. `API_SECRET_STORE_NAMES` *(secret version only)* — the name(s) of the secret(s) you stored in Peliqan's Secret Store

### Setup in Peliqan

1. Create a new Data App, set App Type to **"API endpoint handler"**, paste the script.
2. Go to **Build → API Endpoints → "+"** to create the endpoint.
3. Set Method = POST, choose your authorization type, select the app as handler.
4. The Final URL is shown — use it in Postman or configure the source system to POST to it.

### Testing with Postman

- **JWT auth:** Headers → `Authorization: JWT <your-peliqan-api-token>`
- **Secret auth:** Authorization tab → Bearer Token → paste your secret key
- Body → binary → select your CSV file
- Optional: Headers → `X-File-name: your_file.csv`

If the CSV columns do not match `EXPECTED_COLUMNS`, you will get a 500 with a message listing exactly which columns are missing or unexpected. If the payload is too large (Peliqan rejects with 413), split the CSV into smaller batches.
