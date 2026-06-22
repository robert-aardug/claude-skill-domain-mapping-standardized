## Primary Key (present on every table)
- The source table's primary key (ID, RecordID, or similar) → `x_aa_source_id` (char) — **always Direct**.
  Store as a char for reconciliation, not resolved as a relation.
  Never classify as Relational.

## Audit Fields (common on most tables)
Common source audit field patterns and their Odoo equivalents:
- created_at / created_on / CreatedDate → create_date (Direct)
- created_by / CreatedBy / creator → create_uid (Relational, default to admin)
- updated_at / modified_at / ModifiedDate → write_date (Direct)
- updated_by / ModifiedBy / modifier → write_uid (Relational)
- company / division / CompanyID → company_id (Relational)

Display-only audit copies (CreatedByName, ModifiedByName) → Skip.

## Denormalized Display Fields
Pattern: SomeField (ID/reference) + SomeFieldName/SomeFieldCode/SomeFieldDescription
→ Map the ID/reference field, skip the display copies with a note.

Example: CustomerID (map as Relational → res.partner) + CustomerName (Skip —
derivable from CustomerID → res.partner.name).

## Status / State Fields
Source status codes often need mapping to Odoo selection field values.
Document the mapping table in Notes (e.g., "Source status 1=Active → Odoo state='sale'").
If no Odoo equivalent exists, create a custom x_aa_ selection field.

## Computed / Totals Fields
Fields that are totals, balances, or aggregates computed by the source ERP
are typically Derived (Odoo computes them) or Skip (if Odoo recomputes on import).
Document why the field is not directly migrated.