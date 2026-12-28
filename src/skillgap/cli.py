from __future__ import annotations

import argparse
import json
from pathlib import Path

from skillgap.analyzer import analyze_gap, load_catalog


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze resume skills against a target role.")
    parser.add_argument("--catalog", default="data/sample_skills.json", help="Path to skills JSON.")
    parser.add_argument("--role", default="backend_junior", help="Target role key.")
    parser.add_argument("--skills", nargs="+", required=True, help="List of skills you have.")
    args = parser.parse_args()

    catalog = load_catalog(Path(args.catalog))
    report = analyze_gap(args.skills, args.role, catalog)
    print(json.dumps(report.__dict__, indent=2))


if __name__ == "__main__":
    main()