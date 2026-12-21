"""Compare two complete Microsoft Graph group snapshots offline. No sign-in needed."""

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def records(snapshot):
    """Stop when Graph reports more pages or the saved response is incomplete."""
    rows = snapshot["value"]
    if snapshot.get("@odata.nextLink") or snapshot.get("@odata.count", len(rows)) != len(rows):
        raise ValueError("Incomplete results. Check for additional pages before comparing.")
    if len({item["id"] for item in rows}) != len(rows):
        raise ValueError("Duplicate IDs in the response. Check the input.")
    return rows


def group_type(group):
    # Some Microsoft 365 groups also have securityEnabled set to true.
    if "Unified" in group["groupTypes"]:
        return "Microsoft 365"
    flags = (group["mailEnabled"], group["securityEnabled"])
    return {
        (False, True): "Security",
        (True, True): "Mail-enabled security",
        (True, False): "Distribution",
    }.get(flags, "Unclassified")


def compare(direct, transitive):
    # The memberOf endpoint can also include other directory objects.
    direct_ids = {
        item["id"] for item in records(direct)
        if item["@odata.type"] == "#microsoft.graph.group"
    }
    groups = records(transitive)
    missing = direct_ids - {group["id"] for group in groups}
    if missing:
        raise ValueError("A direct group is missing from the full set. Recheck both snapshots.")

    rows = []
    for group in sorted(groups, key=lambda entry: entry["displayName"].casefold()):
        rows.append({
            "Group": group["displayName"],
            "Membership": "Direct" if group["id"] in direct_ids else "Indirect only",
            "Type": group_type(group),
            "Security enabled": {True: "Yes", False: "No"}.get(group["securityEnabled"], "Unknown"),
            "Visibility": group["visibility"] or "Unspecified",
            "Group ID": group["id"],
        })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--direct", type=Path, default=ROOT / "direct.json")
    parser.add_argument("--transitive", type=Path, default=ROOT / "transitive.json")
    parser.add_argument("--csv", type=Path, help="Optional new output file")
    args = parser.parse_args()
    try:
        first = json.loads(args.direct.read_text(encoding="utf-8-sig"))
        second = json.loads(args.transitive.read_text(encoding="utf-8-sig"))
        rows = compare(first, second)
        if args.csv and rows:
            with args.csv.open("x", encoding="utf-8", newline="") as out:
                writer = csv.DictWriter(out, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(f"Review stopped. {exc}")

    direct = sum(row["Membership"] == "Direct" for row in rows)
    print(f"Groups reviewed: {len(rows)}")
    print(f"Direct: {direct}")
    print(f"Indirect only: {len(rows) - direct}")
    print(f"Security enabled: {sum(row['Security enabled'] == 'Yes' for row in rows)}")
    for kind, count in sorted(Counter(row["Type"] for row in rows).items()):
        print(f"{kind}: {count}")
    for row in rows:
        if row["Membership"] == "Indirect only":
            print(f"Check membership path: {row['Group']}")


if __name__ == "__main__":
    main()
