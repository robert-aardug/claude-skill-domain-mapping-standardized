## Common Source-to-Odoo Type Conversions

| Source Type | Default Odoo Type | Notes |
|---|---|---|
| string / varchar / nvarchar / text | char | Use `text` for known long-content fields |
| integer / int / smallint / bigint | integer | |
| float / double / decimal / numeric | float | Use `monetary` only if Odoo target is a monetary field |
| date | date | |
| datetime / timestamp | datetime or date | Strip time component when mapping to `date` |
| boolean / bool / bit | boolean | 0/1 integer flags → boolean |
| binary / blob / varbinary | binary | Typically images or documents |
| ID / foreign key reference | many2one | Always Relational category; identify target model |
| enum / selection | selection | Map source codes to Odoo selection values in Notes |

## General Rules
- Foreign key fields (IDs referencing another table) → Relational category, `many2one` type.
  Document the resolution path in Notes.
- If the source type is unknown, infer from field name and description.
- When a source monetary field maps to an Odoo `monetary` field, ensure
  `currency_id` is also mapped (usually Derived or Relational).
