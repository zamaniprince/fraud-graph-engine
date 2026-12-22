"""CSV ingestion and analysis CLI."""
import argparse
import csv
import json
from pathlib import Path
from .engine import FraudRiskEngine
from .storage import SQLiteStore


def main():
    parser = argparse.ArgumentParser(description="Graph-based fraud risk analysis")
    parser.add_argument("csv_file", help="CSV with record_type, entity/relationship columns")
    parser.add_argument("--db", default="risk_engine.db")
    parser.add_argument("--output", default="-")
    args = parser.parse_args()
    with open(args.csv_file, newline="", encoding="utf-8") as handle:
        engine = FraudRiskEngine()
        engine.ingest_records(csv.DictReader(handle))
    store = SQLiteStore(args.db)
    store.save(engine)
    report = {"summary": engine.summary(), "accounts": engine.analyze_all()}
    rendered = json.dumps(report, indent=2, default=str)
    if args.output == "-":
        print(rendered)
    else:
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
