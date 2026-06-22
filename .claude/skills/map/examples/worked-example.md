# Worked Example

The following rows illustrate a mapping from a generic source ERP
`CustomerOrder` entity to Odoo `sale.order`. One row per category,
at the expected level of detail.

### Direct

| Source Field | Source Type | Category | Odoo Field | Odoo Type | Odoo Model | Related Model | Notes |
|---|---|---|---|---|---|---|---|
| OrderDate | datetime | Direct | date_order | datetime | sale.order |  | Direct mapping. Source datetime → Odoo datetime, no conversion needed. |

The semantic match is unambiguous: both fields represent when the order was placed.
Related Model is empty because the field is not relational.

### Relational

| Source Field | Source Type | Category | Odoo Field | Odoo Type | Odoo Model | Related Model | Notes |
|---|---|---|---|---|---|---|---|
| CustomerID | integer | Relational | partner_id | many2one | sale.order | res.partner | Customer account. Requires lookup: source CustomerID → Odoo res.partner via x_aa_source_id. |

The field is a foreign key to another entity. `Odoo Type` holds the raw relational type;
`Related Model` holds the target model. Notes specify the resolution path.

### Custom

| Source Field | Source Type | Category | Odoo Field | Odoo Type | Odoo Model | Related Model | Notes |
|---|---|---|---|---|---|---|---|
| DeliveryInstructions | text | Custom | x_aa_delivery_instructions | text | sale.order |  | Free-text delivery instructions for the warehouse. No native Odoo equivalent on sale.order; note field on picking is per-move, not per-order. |

Notes explain *why* there is no native equivalent — not just "no equivalent"
but what Odoo offers instead and why it doesn't fit.

### Derived

| Source Field | Source Type | Category | Odoo Field | Odoo Type | Odoo Model | Related Model | Notes |
|---|---|---|---|---|---|---|---|
| — | — | Derived | state | selection | sale.order |  | Set to 'sale' for all migrated confirmed orders. Source status codes mapped: 1=draft→draft, 2=confirmed→sale, 3=cancelled→cancel. |

No source field maps directly. Notes document the derivation logic — in this case
a status code translation table.

### Skip

| Source Field | Source Type | Category | Odoo Field | Odoo Type | Odoo Model | Related Model | Notes |
|---|---|---|---|---|---|---|---|
| CustomerName | string | Skip | — | — | — | — | Denormalized display field. Value derivable from CustomerID → res.partner.name. |

The justification is concise: it's a display copy, and the actual data lives on the
relation. All non-Notes columns use `—` to mark the row as intentionally skipped.
