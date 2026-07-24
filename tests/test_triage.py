from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))
from app import analyze_symptoms, build_pdf_report


def test_high_risk_assessment():
    patient = {"name": "Jane", "age": 54, "sex": "Female", "contact": "555"}
    symptoms = ["severe headache", "vision changes", "loss of consciousness"]
    risk, warning, score = analyze_symptoms(patient, symptoms)
    assert risk == "High"
    assert score >= 10
    assert "emergency" in warning.lower() or "urgent" in warning.lower()


def test_pdf_report_generation():
    patient = {"name": "Jane", "age": 54, "sex": "Female", "contact": "555"}
    pdf_bytes = build_pdf_report(patient, ["severe headache"], "Medium", "Prompt assessment", 6)
    assert isinstance(pdf_bytes, (bytes, bytearray))
    assert len(pdf_bytes) > 0
