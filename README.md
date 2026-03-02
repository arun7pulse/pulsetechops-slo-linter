
# PulseTechOps SLO Policy Linter

Validate SLO (Service Level Objective) definitions for completeness and hygiene. Use it locally or in CI to enforce SRE governance.

## Install
```bash
python -m venv .venv && source .venv/bin/activate
pip install pyyaml
```

## Usage
```bash
python -m slo_linter.cli examples/sample_slos.yaml
```

Exit codes: `0` for pass, `1` for findings per policy, `2` for parse errors.

## Why
Consistent SLOs reduce toil and clarify reliability targets across services.

## License
MIT
