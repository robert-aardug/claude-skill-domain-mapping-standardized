---
name: new-domain
description: Start mapping a new ERP domain. Guides through domain
  understanding, table/model identification, and metadata collection.
  Use when beginning work on a new domain batch like Subscriptions,
  Invoicing, or Accounts. Trigger this skill when the user wants to
  start on a new area, says things like "let's do invoicing next",
  "I want to map GL accounts", "add a new domain", or asks about
  setting up metadata for a batch of tables.
---
# New Domain Setup: $ARGUMENTS

## Phase 1: Understand the Domain
Establish how both systems model this domain before any field work.

Determine:
1. **Source ERP's data model**: primary business object, config/reference
   tables, child/detail records, relationships
2. **Odoo 18's data model**: primary model, expected data flow
   (e.g., quotation → confirmation → subscription), mandatory fields,
   computed state
3. **Architectural asymmetries** — check for these common patterns:
   - Source standalone entity vs Odoo flags on broader entity
   - Source richer config than Odoo offers natively
   - Source denormalizes; Odoo uses relational lookups
   - Odoo distributes across models without shared keyword

Use your knowledge, but **always use web search** of official Odoo docs
for domain understanding. Ask the user for additional clarification
or documentation excerpts as needed.

## Phase 2: Identify Tables and Models
Classify relevance:
- **Primary** — core business entities and lines/details
- **Secondary** — config/reference tables for resolving relations
- **Tertiary** — reports, wizards, transient models (usually skip)

Check: has any prior domain already mapped shared tables?
(Check /mappings/ for existing workbooks if available.)

Agree on batch scope before requesting metadata.

## Phase 3: Collect Metadata
Tell the user which metadata files are needed (primary tables first)
and where to place them:

- `/metadata/source/{EntityName}.csv` — one file per source table.
  Use `python create_source_metadata.py {EntityName}` to generate the
  blank template, then fill in Name, Type, and Description for each field.
- `/metadata/odoo/{model.name}.csv` — exact Odoo model name,
  e.g. `res.partner.csv`, `account.payment.term.line.csv`

**Source metadata columns**: Name, Type, Description
**Odoo metadata columns**: Field Name, Field Type, Field Label,
  Field Help, Model, Related Model

**How to extract Odoo metadata:**
1. Activate Developer Mode in Odoo Settings.
2. Go to Technical → Database Structure → Fields.
3. Filter by Model Name, select all fields, export as CSV.

Once the user confirms the files are in place, read them from the
metadata folders to verify completeness before proceeding to /map.

Also create the domain's CSV output folder: `mappings/data/{domain}/`.
This is where /map will write its CSV source files.

Ask for additional context as dependencies surface.
