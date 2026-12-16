"""Check normalized object-storage settings offline."""
import argparse
import json
import sys
from pathlib import Path

BUCKET_FLAGS = ("BlockPublicAcls", "IgnorePublicAcls", "BlockPublicPolicy", "RestrictPublicBuckets")


def evaluate(provider, settings):
    if provider in ("aws", "huawei"):
        expected = dict.fromkeys(BUCKET_FLAGS, True)
    elif provider == "azure":
        expected = {"allowBlobPublicAccess": False}
    elif provider == "gcp":
        mode = settings.get("publicAccessPrevention")
        if mode == "enforced":
            return "PASS", "Bucket enforces public access prevention"
        if mode == "inherited":
            return "REVIEW", "Check the effective organization policy"
        return "REVIEW", "Missing or invalid publicAccessPrevention"
    else:
        raise ValueError(f"Unsupported provider {provider!r}")

    gaps = []
    unknown = []
    for key, required in expected.items():
        value = settings.get(key)
        if type(value) is not bool:
            unknown.append(key)
        elif value != required:
            gaps.append(key)
    if gaps:
        return "GAP", "Check local setting " + ", ".join(gaps)
    if unknown:
        return "REVIEW", "Missing or invalid " + ", ".join(unknown)
    return "PASS", "All required local settings present"


def audit(records):
    if not isinstance(records, list) or not records:
        raise ValueError("Expected a nonempty array of records")
    results = []
    for index, record in enumerate(records, 1):
        if not isinstance(record, dict) or not isinstance(record.get("settings"), dict):
            raise ValueError(f"Record {index} requires a settings object")
        name = record.get("resource")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Record {index} requires a resource name")
        provider = record.get("provider")
        status, reason = evaluate(provider, record["settings"])
        results.append(dict(provider=provider, resource=name, status=status, reason=reason))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    try:
        results = audit(json.loads(args.snapshot.read_text(encoding="utf-8")))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(results, indent=2))
    return int(any(row["status"] != "PASS" for row in results))


if __name__ == "__main__":
    sys.exit(main())
