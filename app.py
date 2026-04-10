from flask import Flask, render_template, request, send_file
import pandas as pd
import os
from sklearn.ensemble import RandomForestClassifier
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from datetime import datetime

app = Flask(__name__)

# ======================
# LOAD DATASET
# ======================

df = pd.read_csv("Training.csv")

symptom_columns = [col for col in df.columns if col.startswith("Symptom_")]

all_unique_symptoms = set()
for col in symptom_columns:
    all_unique_symptoms.update(df[col].dropna().unique())

all_symptoms = sorted([s.strip() for s in all_unique_symptoms])

def create_binary_features(row):
    row_symptoms = set()
    for col in symptom_columns:
        if pd.notna(row[col]):
            row_symptoms.add(row[col].strip())
    return [1 if symptom in row_symptoms else 0 for symptom in all_symptoms]

X = df.apply(create_binary_features, axis=1)
X = pd.DataFrame(X.tolist(), columns=all_symptoms)
y = df["Disease"]

model = RandomForestClassifier(n_estimators=150)
model.fit(X, y)

# ======================
# GLOBAL VARIABLES
# ======================

last_prediction = ""
last_probability = 0
last_top3 = []

# ======================
# ROUTES
# ======================

@app.route("/")
def home():
    return render_template("index.html", symptoms=all_symptoms)

@app.route("/predict", methods=["POST"])
def predict():
    global last_prediction, last_probability, last_top3

    selected_symptoms = request.form.getlist("symptoms")

    input_vector = [1 if symptom in selected_symptoms else 0 for symptom in all_symptoms]

    probs = model.predict_proba([input_vector])[0]
    diseases = model.classes_

    disease_probs = list(zip(diseases, probs))
    disease_probs = sorted(disease_probs, key=lambda x: x[1], reverse=True)

    top3 = disease_probs[:3]

    prediction = top3[0][0]
    probability = round(top3[0][1] * 100, 2)

    last_prediction = prediction
    last_probability = probability
    last_top3 = top3

    return render_template(
        "index.html",
        symptoms=all_symptoms,
        prediction=prediction,
        prob=probability,
        top3=top3
    )

@app.route("/download")
def download():
    if not os.path.exists("reports"):
        os.makedirs("reports")

    file_path = f"reports/report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

    doc = SimpleDocTemplate(file_path)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("AI Health Prediction Report", styles['Heading1']))
    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph(f"Predicted Disease: {last_prediction}", styles['Normal']))
    elements.append(Paragraph(f"Confidence: {last_probability}%", styles['Normal']))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph("Top 3 Possible Diseases:", styles['Heading2']))
    elements.append(Spacer(1, 0.2 * inch))

    for disease, prob in last_top3:
        elements.append(Paragraph(f"{disease} - {round(prob*100,2)}%", styles['Normal']))

    doc.build(elements)

    return send_file(file_path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)