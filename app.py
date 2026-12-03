from flask import Flask, render_template, request, jsonify, make_response
from hematology import analyze_cbc
from datetime import datetime
import io

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.post("/api/analyze")
def analyze():
    data = request.get_json(silent=True) or {}
    try:
        result = analyze_cbc(data)
        return jsonify(result)
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

@app.post("/api/report")
def report():
    data = request.get_json(silent=True) or {}
    try:
        result = analyze_cbc(data)
    except (ValueError, TypeError) as exc:
        return jsonify({"error": str(exc)}), 400

    lines = [
        "AI-ASSISTED HEMATOLOGY CBC SUMMARY",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "PATIENT",
        f"Name: {data.get('patient_name') or 'Not provided'}",
        f"Age: {data.get('age') or 'Not provided'}",
        f"Sex: {data.get('sex') or 'Not provided'}",
        "",
        "CBC PARAMETERS",
    ]
    for item in result["parameters"]:
        lines.append(f"{item['name']}: {item['value']} {item['unit']} - {item['status']}")
    lines += ["", "INTERPRETATION SUPPORT"]
    lines += [f"- {note}" for note in result["notes"]]
    lines += [
        "",
        "DISCLAIMER: Educational decision-support only. This report is not a diagnosis.",
        "Review results with a qualified healthcare professional and the laboratory's",
        "validated, age-/sex-specific reference intervals."
    ]
    content = "\n".join(lines)
    response = make_response(content)
    response.headers["Content-Type"] = "text/plain; charset=utf-8"
    response.headers["Content-Disposition"] = "attachment; filename=hematology_report.txt"
    return response

if __name__ == "__main__":
    app.run(debug=True)
