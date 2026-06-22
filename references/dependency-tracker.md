# Cross-Domain Dependencies

## Migration Order
1. Foundational: res.company, res.users, res.currency, uom.uom,
   account.tax, account.account, account.payment.term
2. Master data: products, partners, plans/configurations
3. Transactional: orders, lines, invoices

## Mapped (domain → workbook)
<!-- Add entries as domains are completed, e.g.: -->
<!-- - Customers: /mappings/customers_mapping.xlsx -->

## Dependency Chain
<!-- Document cross-domain dependencies as they emerge, e.g.: -->
<!-- ```
res.partner ──► sale.order / sale.order.line
uom.uom ────► product.template ──► sale.order.line
``` -->

## Pending Dependencies
<!-- List unresolved cross-domain references, e.g.: -->
<!-- - account.account: GL fields on product.template not yet mapped -->
<!-- - res.users: created_by / modified_by fields across all domains -->
