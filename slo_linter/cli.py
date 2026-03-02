
import argparse, sys, json
try:
    import yaml
except Exception:  # pragma: no cover
    yaml = None
from slo_linter.core import validate, report_json

def _load(path: str):
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
        if path.endswith((".yaml", ".yml")):
            if yaml is None:
                raise RuntimeError("PyYAML not installed. Use: pip install pyyaml")
            return yaml.safe_load(text)
        return json.loads(text)

def main():
    ap = argparse.ArgumentParser(description="PulseTechOps SLO Policy Linter")
    ap.add_argument("file", help="Path to SLO file (YAML/JSON)")
    ap.add_argument("--fail-on-warn", action="store_true", help="Exit non-zero on warnings")
    args = ap.parse_args()

    try:
        doc = _load(args.file)
    except Exception as e:
        print(json.dumps({"error": f"Failed to parse: {e}"}), file=sys.stderr)
        sys.exit(2)

    findings, score = validate(doc)
    print(report_json(findings, score))

    has_err = any(f["level"] == "error" for f in findings)
    has_warn = any(f["level"] == "warn" for f in findings)
    if has_err or (args.fail_on_warn and has_warn):
        sys.exit(1)
    sys.exit(0)

if __name__ == "__main__":
    main()
