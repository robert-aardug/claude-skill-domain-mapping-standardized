"""
Create a blank source metadata CSV template for a source ERP entity.

Usage:
    python create_source_metadata.py <EntityName>

Creates metadata/source/<EntityName>.csv with columns:
    Name, Type, Description

Fill in the rows manually or paste from your ERP's field export/documentation.
Each row should describe one field from the source entity.

Example:
    python create_source_metadata.py CustomerInvoice
"""

import argparse
import csv
import sys
from pathlib import Path

METADATA_DIR: Path = Path(__file__).resolve().parent / "metadata" / "source"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create a blank source metadata CSV template.",
        epilog="Fill in Name, Type, and Description for each source field.",
    )
    parser.add_argument(
        "entity",
        help="Source entity name, e.g. 'CustomerInvoice' or 'SalesOrderLine'",
    )
    args = parser.parse_args()

    out_path = METADATA_DIR / f"{args.entity}.csv"

    if out_path.exists():
        print(f"File already exists: {out_path}")
        print("Delete it first if you want to start fresh.")
        sys.exit(1)

    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Type", "Description"])

    print(f"Created: {out_path}")
    print()
    print("Next steps:")
    print(f"  1. Open {out_path.name} and add one row per source field.")
    print("  2. Name  — technical field name from the source ERP")
    print("  3. Type  — source field type (e.g. string, integer, datetime, boolean)")
    print("  4. Description — short description of what the field stores")
    print()
    print("Once the file is populated, place the matching Odoo model CSV in")
    print("metadata/odoo/ and run /new-domain to begin mapping.")


if __name__ == "__main__":
    main()
