
import json
from typing import Tuple, List, Dict, Any

REQUIRED_TOP_LEVEL = ["service", "owner", "env", "slos"]
ALLOWED_ENVS = {"production", "staging", "dev"}

def _err(msg: str, path: str) -> Dict[str, Any]:
    return {"level": "error", "message": msg, "path": path}

def _warn(msg: str, path: str) -> Dict[str, Any]:
    return {"level": "warn", "message": msg, "path": path}

def validate(doc: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], int]:
    """Return (findings, score). score=100 - (errors*10 + warns*2), min 0"""
    findings: List[Dict[str, Any]] = []

    for k in REQUIRED_TOP_LEVEL:
        if k not in doc:
            findings.append(_err(f"Missing required field: '{k}'", k))

    if "env" in doc and doc["env"] not in ALLOWED_ENVS:
        findings.append(_warn(f"Unknown env '{doc['env']}'. Expected one of {sorted(ALLOWED_ENVS)}", "env"))

    slos = doc.get("slos", [])
    if not isinstance(slos, list) or not slos:
        findings.append(_err("At least one SLO is required", "slos"))
    else:
        for i, slo in enumerate(slos):
            path = f"slos[{i}]"
            name = slo.get("name")
            obj = slo.get("objective")
            window = slo.get("window")
            sli = slo.get("sli")

            if not name:
                findings.append(_err("SLO must have a 'name'", f"{path}.name"))
            if not isinstance(obj, (int, float)):
                findings.append(_err("SLO 'objective' must be a number", f"{path}.objective"))
            elif not (80 <= float(obj) <= 100):
                findings.append(_warn("Objective typically between 80 and 100", f"{path}.objective"))

            if not window or not isinstance(window, str) or not window.endswith(("d","h")):
                findings.append(_err("SLO 'window' must end with 'h' or 'd' (e.g., 30d, 720h)", f"{path}.window"))

            if not isinstance(sli, dict):
                findings.append(_err("Missing 'sli' definition", f"{path}.sli"))
            else:
                t = sli.get("type")
                if t not in {"events", "latency", "custom"}:
                    findings.append(_err("SLI type must be one of: events|latency|custom", f"{path}.sli.type"))
                if t == "events":
                    if not all(k in sli for k in ("good_events", "total_events")):
                        findings.append(_err("Events SLI requires 'good_events' and 'total_events'", f"{path}.sli"))
                if t == "latency":
                    thr = sli.get("threshold_ms")
                    if thr is None or not isinstance(thr, (int, float)):
                        findings.append(_err("Latency SLI requires numeric 'threshold_ms'", f"{path}.sli.threshold_ms"))

    # Compute score
    errors = sum(1 for f in findings if f["level"] == "error")
    warns  = sum(1 for f in findings if f["level"] == "warn")
    score = max(0, 100 - errors * 10 - warns * 2)
    return findings, score

def report_json(findings: List[Dict[str, Any]], score: int) -> str:
    return json.dumps({"score": score, "findings": findings}, indent=2)
