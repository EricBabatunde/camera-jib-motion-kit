"""Merge worker results (work/measure/results/<name>.json) into cad/params/dimensions.yaml.

Usage: python merge_results.py [--apply] [--revision N] name [name ...]

- A result key may be bare ("frame_tube_w") or dotted ("sa2_fulcrum.yoke_plate_t").
  A bare key must exist in exactly one section of the yaml.
- desc and target_grade are kept from the yaml; value, unit, grade, method, frames,
  uncertainty, clips, notes and plausibility come from the result.
- Keys starting with "_" and keys not in the yaml are reported, never added
  (a new yaml key needs an approved diff).
- Without --apply it prints a dry run only.
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
YAML = ROOT / "cad" / "params" / "dimensions.yaml"
RES = ROOT / "work" / "measure" / "results"
FIELDS = ["value", "unit", "grade", "method", "frames", "uncertainty", "clips", "notes", "plausibility"]


class ND(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def locate(doc, key):
    if "." in key:
        sec, k = key.split(".", 1)
        return (sec, k) if sec in doc and isinstance(doc[sec], dict) and k in doc[sec] else None
    hits = [s for s, v in doc.items() if isinstance(v, dict) and key in v and s != "_meta"]
    return (hits[0], key) if len(hits) == 1 else None


def main(argv):
    apply = "--apply" in argv
    rev = None
    if "--revision" in argv:
        rev = int(argv[argv.index("--revision") + 1])
    names = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] != "--revision")]
    doc = yaml.safe_load(YAML.read_text())
    skipped = []
    for name in names:
        res = json.loads((RES / f"{name}.json").read_text())
        for key, entry in res.items():
            if key.startswith("_") or not isinstance(entry, dict) or "value" not in entry:
                skipped.append(f"{name}:{key}")
                continue
            loc = locate(doc, key)
            if loc is None:
                skipped.append(f"{name}:{key} (not a unique yaml key)")
                continue
            sec, k = loc
            old = doc[sec][k].get("value")
            for f in FIELDS:
                if f in entry:
                    doc[sec][k][f] = entry[f]
            v = entry["value"]
            vs = v if not isinstance(v, (dict, list)) else f"<{type(v).__name__}>"
            print(f"{sec}.{k}: {old!r} -> {vs} [{entry.get('grade')}]")
    for s in skipped:
        print("SKIPPED", s)
    if apply:
        if rev is not None:
            doc["_meta"]["revision"] = rev
        YAML.write_text(yaml.dump(doc, Dumper=ND, sort_keys=False, allow_unicode=False, width=120))
        print("written", YAML)
    else:
        print("dry run (use --apply)")


if __name__ == "__main__":
    main(sys.argv[1:])
