"""
Peliqan API Endpoint Handler — POST, Public Authorization with Secret Key
=========================================================================
Use this version when you want to share the endpoint with an external party
(e.g. a client or supplier) WITHOUT sharing your Peliqan JWT API token.

How the secret authorization works:
    1. Generate a strong random key (~50 chars) using a password manager.
    2. Store it in Peliqan: Connect -> Add new connection ->
       "Peliqan Secret Store" -> name it -> paste the key -> Save.
    3. Add the secret's name to API_SECRET_STORE_NAMES below.
    4. Set the endpoint's Authorization to "Public" in Peliqan.
    5. The handler checks every request against the stored secrets.
       Anyone without the key gets a 401 Unauthorized.

Share the secret key (not your JWT token) with the external party.
They send it as a Bearer token: Authorization: Bearer <secret-key>

NOTE: each upload REPLACES the table contents. Upload the full ERP
extract each time. For accumulation across multiple uploads, change
TARGET_TABLE per batch (e.g. append a date suffix).
"""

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
TARGET_TABLE  = "your_raw_table"    # e.g. "raw_supplier_products"

# Names of the secrets stored in Peliqan Secret Store.
# Add multiple names to approve more than one key (e.g. one per sender).
API_SECRET_STORE_NAMES = [
    "your_secret_name",     # replace with the name you gave in Peliqan
    # "another_secret",     # add more if needed
]

# Every column you expect in the incoming CSV, in any order.
EXPECTED_COLUMNS = [
    "column_one",
    "column_two",
    "column_three",
    # ... add all columns from your CSV here
]

# Columns whose values should be converted to numbers.
# Leave as an empty list [] if no normalization is needed.
NUMERICAL_COLUMNS = [
    # "price",
    # "quantity",
    # "tax_amount",
]

# ═══════════════════════════════════════════════════════════════════════


def _load_approved_secrets():
    """Retrieve all approved secret values from Peliqan Secret Store."""
    approved = set()
    for name in API_SECRET_STORE_NAMES:
        try:
            secret = Peliqan.get_secret(name)
            if secret:
                approved.add(str(secret).strip())
        except Exception:
            pass  # secret not found — skip rather than crash
    return approved


def _authorize(request, approved_secrets):
    """
    Check the Authorization header against stored secrets.
    Accepts:  Authorization: Bearer <secret-key>
    Returns True if authorized, False otherwise.
    """
    headers     = request.get("headers", {})
    auth_header = headers.get("Authorization", "") or headers.get("authorization", "")
    if not auth_header.startswith("Bearer "):
        return False
    provided_key = auth_header[len("Bearer "):].strip()
    return provided_key in approved_secrets


def _normalize_number(value):
    """Strip commas/whitespace from a string and return a float, or None."""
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
        return repr(value)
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
    # ── Step 1: Authorize the request ─────────────────────────────────
    approved_secrets = _load_approved_secrets()

    if not approved_secrets:
        return {"status": "error", "message": "No API secrets configured."}, 500

    if not _authorize(request, approved_secrets):
        return {"status": "error", "message": "Unauthorized."}, 401

    # ── Step 2: Read and decode the CSV body ───────────────────────────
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

    # ── Step 3: Validate column headers ───────────────────────────────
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

    # ── Step 4: Enrich rows with tracking metadata ─────────────────────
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

    # ── Step 5: Store in Peliqan DW ────────────────────────────────────
    # Bearer token is the secret key, not a JWT — use a class-level call
    # to get a DW handle without instantiating with the secret as a JWT.
    jwt = request.get("headers", {}).get("Authorization", "").replace("Bearer ", "").strip()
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

    # ── Step 6: Return success response ───────────────────────────────
    return {
        "status":        "ok",
        "message":       "CSV received and stored in Peliqan DW",
        "batch_id":      batch_id,
        "rows_received": len(records),
        "target_table":  f"{dw.DW_NAME}.{TARGET_SCHEMA}.{TARGET_TABLE}",
    }
