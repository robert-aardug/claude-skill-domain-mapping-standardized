import csv
import io
import uuid
from datetime import datetime, timezone

# ═══════════════════════════════════════════════════════════════════════
#  CONFIGURATION — the only section you need to change per project
# ═══════════════════════════════════════════════════════════════════════

# Target location in Peliqan DW.
# TARGET_SCHEMA is created automatically if it does not exist.
TARGET_SCHEMA = "your_schema"       # e.g. "erp_migration"
TARGET_TABLE  = "your_raw_table"    # e.g. "raw_customer_invoices"

# Every column you expect in the incoming CSV, in any order.
# Requests with missing or extra columns are rejected.
EXPECTED_COLUMNS = [
    "column_one",
    "column_two",
    "column_three",
    # add more columns here ...
]

# Columns that should be stored as numbers.
# Commas and surrounding whitespace are stripped before conversion.
# Leave empty if no normalization is needed.
NUMERICAL_COLUMNS = [
    # "price",
    # "quantity",
    # "tax_amount",
]

# ═══════════════════════════════════════════════════════════════════════
#  NOTE: each upload REPLACES the table contents.
#  Upload the full ERP extract each time. For accumulation across
#  multiple uploads, change TARGET_TABLE per batch (e.g. append date).
# ═══════════════════════════════════════════════════════════════════════


def _normalize_number(value):
    if not value or not str(value).strip():
        return None
    try:
        return float(str(value).replace(",", "").strip())
    except ValueError:
        return None


def _sql_literal(value):
    """Return a SQL literal for a Python value."""
    if value is None:
        return "NULL"
    if isinstance(value, float):
        return repr(value)       # e.g. 1250.0
    if isinstance(value, int):
        return str(value)
    escaped = str(value).replace("'", "''")
    return f"'{escaped}'"


def _build_select_sql(records):
    """Convert a list of dicts to a UNION ALL SELECT statement."""
    parts = []
    for row in records:
        cols = ", ".join(
            f"{_sql_literal(v)} AS \"{k}\""
            for k, v in row.items()
        )
        parts.append(f"SELECT {cols}")
    return "\nUNION ALL\n".join(parts)


def handler(request):
    # ── 1. Read and decode the CSV body ───────────────────────────────
    try:
        raw = request.get("data", "")
        if isinstance(raw, bytes):
            text = raw.decode("utf-8-sig")
        else:
            text = str(raw).lstrip("﻿")    # strip BOM if present
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
    except Exception as exc:
        return {"status": "error", "message": f"Failed to parse CSV: {exc}"}, 400

    if not rows:
        return {"status": "error", "message": "CSV body is empty."}, 400

    # ── 2. Validate that all expected columns are present ──────────────
    actual  = set(rows[0].keys())
    missing = sorted(set(EXPECTED_COLUMNS) - actual)
    extra   = sorted(actual - set(EXPECTED_COLUMNS))

    if missing or extra:
        return {
            "status":  "error",
            "message": (
                f"CSV header does not match expected structure. "
                f"Missing columns: {missing}. Extra columns: {extra}. "
                f"Actual columns: {sorted(actual)}"
            ),
        }, 400

    # ── 3. Build records with tracking metadata ────────────────────────
    batch_id        = str(uuid.uuid4())
    received_at     = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    headers         = request.get("headers", {})
    source_filename = headers.get("X-File-name", "") or headers.get("x-file-name", "")

    records = []
    for i, row in enumerate(rows, start=1):
        for col in NUMERICAL_COLUMNS:
            if col in row:
                row[col] = _normalize_number(row[col])

        records.append({
            "ingest_id":          f"{batch_id}-{i:06d}",
            "batch_id":           batch_id,
            "row_number":         i,
            "source_filename":    source_filename,
            "received_at":        received_at,
            "processing_status":  "new",
            "processing_message": "",
            **row,
        })

    # ── 4. Store in Peliqan DW ─────────────────────────────────────────
    # Peliqan is injected by the runtime — not a regular import.
    jwt = request.get("headers", {}).get("Authorization", "").replace("JWT ", "").strip()
    dw  = Peliqan(jwt)

    dw.get_or_create_schema(TARGET_SCHEMA, database_name=dw.DW_NAME)

    sql = _build_select_sql(records)
    dw.upsert_query(
        TARGET_TABLE,
        sql,
        schema_name=TARGET_SCHEMA,
        database_name=dw.DW_NAME,
        materialize=True,
    )

    return {
        "status":        "ok",
        "message":       "CSV received and stored in Peliqan DW",
        "batch_id":      batch_id,
        "rows_received": len(records),
        "target_table":  f"{dw.DW_NAME}.{TARGET_SCHEMA}.{TARGET_TABLE}",
    }
