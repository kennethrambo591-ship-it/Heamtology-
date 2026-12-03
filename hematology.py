"""Rule-based educational CBC interpretation helper. Not a diagnostic device."""

# Illustrative adult reference intervals only. Laboratories and populations vary.
RANGES = {
    "hemoglobin": {"name": "Hemoglobin", "unit": "g/dL", "low": 12.0, "high": 17.5},
    "rbc": {"name": "RBC count", "unit": "million/µL", "low": 4.0, "high": 5.9},
    "wbc": {"name": "WBC count", "unit": "cells/µL", "low": 4000, "high": 11000},
    "platelets": {"name": "Platelet count", "unit": "cells/µL", "low": 150000, "high": 450000},
    "mcv": {"name": "MCV", "unit": "fL", "low": 80, "high": 100},
    "mch": {"name": "MCH", "unit": "pg", "low": 27, "high": 33},
    "mchc": {"name": "MCHC", "unit": "g/dL", "low": 32, "high": 36},
}

def _number(data, key, required=True):
    raw = data.get(key)
    if raw in (None, ""):
        if required:
            raise ValueError(f"Missing required value: {key}")
        return None
    value = float(raw)
    if value < 0:
        raise ValueError(f"{key} cannot be negative")
    return value

def analyze_cbc(data):
    parameters = []
    values = {}
    for key, ref in RANGES.items():
        value = _number(data, key)
        values[key] = value
        if value < ref["low"]:
            status = "Low"
        elif value > ref["high"]:
            status = "High"
        else:
            status = "Within illustrative range"
        parameters.append({
            "key": key, "name": ref["name"], "value": value,
            "unit": ref["unit"], "status": status,
            "reference": f"{ref['low']}–{ref['high']}"
        })

    notes = []
    hb, mcv = values["hemoglobin"], values["mcv"]
    if hb < RANGES["hemoglobin"]["low"]:
        notes.append("Hemoglobin is below the illustrative adult interval; anemia may be considered in clinical context.")
        if mcv < RANGES["mcv"]["low"]:
            notes.append("Low MCV indicates a microcytic pattern. Correlate with iron studies and clinical history.")
        elif mcv > RANGES["mcv"]["high"]:
            notes.append("High MCV indicates a macrocytic pattern. Correlate with B12/folate status, medicines and clinical history.")
        else:
            notes.append("MCV is within the illustrative interval, suggesting a normocytic pattern if anemia is confirmed.")
    if values["wbc"] < RANGES["wbc"]["low"]:
        notes.append("WBC count is low (leukopenia range); review differential count, medicines and clinical context.")
    elif values["wbc"] > RANGES["wbc"]["high"]:
        notes.append("WBC count is high (leukocytosis range); correlate with differential count, symptoms and possible causes.")
    if values["platelets"] < RANGES["platelets"]["low"]:
        notes.append("Platelet count is low (thrombocytopenia range); confirm with smear/repeat testing as appropriate.")
    elif values["platelets"] > RANGES["platelets"]["high"]:
        notes.append("Platelet count is high (thrombocytosis range); correlate with clinical context and repeat testing if indicated.")
    if not notes:
        notes.append("No out-of-range flags were detected against the illustrative intervals entered in this educational tool.")
    notes.append("Automated flags do not replace peripheral smear review, differential count, repeat testing or clinician interpretation.")

    return {
        "patient_name": str(data.get("patient_name", "")).strip(),
        "parameters": parameters,
        "notes": notes,
        "disclaimer": "Educational decision-support only; not a diagnosis or substitute for professional medical review."
    }
