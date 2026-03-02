
from slo_linter.core import validate

def test_validate_minimal():
    doc = {"service":"s","owner":"o","env":"production","slos":[{"name":"n","objective":99.0,"window":"30d","sli":{"type":"events","good_events":"g","total_events":"t"}}]}
    findings, score = validate(doc)
    assert score <= 100
    assert isinstance(findings, list)
