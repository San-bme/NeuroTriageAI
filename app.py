import streamlit as st
from pathlib import Path
from datetime import datetime
from io import BytesIO
import base64

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors


st.set_page_config(page_title="Neurological Triage Assistant", page_icon="🧠", layout="wide")


def analyze_symptoms(patient, symptoms):
    score = 0
    if "severe headache" in symptoms:
        score += 4
    if "vision changes" in symptoms:
        score += 3
    if "weakness" in symptoms:
        score += 3
    if "speech difficulty" in symptoms:
        score += 4
    if "loss of consciousness" in symptoms:
        score += 5
    if "seizure" in symptoms:
        score += 4
    if "confusion" in symptoms:
        score += 2
    if "numbness" in symptoms:
        score += 2
    if "balance problems" in symptoms:
        score += 2
    if "fever" in symptoms:
        score += 1

    if score >= 10:
        risk = "High"
        warning = "Urgent evaluation needed. Seek emergency care immediately if symptoms are sudden or worsening."
    elif score >= 5:
        risk = "Medium"
        warning = "Prompt medical assessment recommended within hours."
    else:
        risk = "Low"
        warning = "Monitor symptoms and contact a clinician if they worsen."

    return risk, warning, score


def build_pdf_report(patient, symptoms, risk, warning, score):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    title = Paragraph("Neurological Triage Report", styles["Title"])
    story.append(title)
    story.append(Spacer(1, 12))

    story.append(Paragraph(f"Patient: {patient['name']}", styles["Heading2"]))
    story.append(Paragraph(f"Age: {patient['age']}", styles["BodyText"]))
    story.append(Paragraph(f"Sex: {patient['sex']}", styles["BodyText"]))
    story.append(Paragraph(f"Contact: {patient['contact']}", styles["BodyText"]))
    story.append(Spacer(1, 12))

    story.append(Paragraph("Symptoms", styles["Heading2"]))
    for symptom in symptoms:
        story.append(Paragraph(f"• {symptom}", styles["BodyText"]))
    story.append(Spacer(1, 12))

    story.append(Paragraph(f"Risk Level: {risk}", styles["Heading2"]))
    story.append(Paragraph(f"Score: {score}", styles["BodyText"]))
    story.append(Paragraph(f"Warning: {warning}", styles["BodyText"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["BodyText"]))

    doc.build(story)
    return buffer.getvalue()


st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(135deg, #0f172a, #1d4ed8); color: #f8fafc; }
    .stTextInput > div > div > input,
    .stNumberInput input[type="number"],
    .stSelectbox > div > div > select,
    .stTextArea > div > div > textarea,
    .stMultiSelect > div > div > div {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 2px solid #38bdf8 !important;
        border-radius: 8px;
        box-shadow: 0 0 0 1px rgba(56, 189, 248, 0.25);
    }
    .stTextInput label, .stNumberInput label, .stSelectbox label, .stTextArea label, .stMultiSelect label {
        color: #fef3c7 !important;
        font-weight: 700;
    }
    .stCaption, .stMarkdown p, .stMarkdown li, .stSubheader, .stHeader, .stTitle {
        color: #ffffff !important;
        text-shadow: 0 1px 2px rgba(2, 6, 23, 0.35);
    }
    .stButton > button {
        background: linear-gradient(90deg, #38bdf8, #2563eb); color: white; border: none; border-radius: 8px;
        box-shadow: 0 6px 18px rgba(37, 99, 235, 0.25);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🧠 Neurological Triage Assistant")
st.caption("A modern clinical triage workflow for initial neurological symptom assessment.")

with st.form("triage_form"):
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Patient name")
        age = st.number_input("Age", min_value=0, max_value=120, step=1)
        sex = st.selectbox("Sex", ["Female", "Male", "Other", "Prefer not to say"])
    with col2:
        contact = st.text_input("Contact number")
        chief_complaint = st.text_area("Chief complaint")
        symptom_options = st.multiselect(
            "Select symptoms",
            [
                "severe headache",
                "vision changes",
                "weakness",
                "speech difficulty",
                "loss of consciousness",
                "seizure",
                "confusion",
                "numbness",
                "balance problems",
                "fever",
            ],
        )

    submitted = st.form_submit_button("Analyze symptoms")

if submitted:
    patient = {"name": name, "age": age, "sex": sex, "contact": contact}
    symptoms = [s for s in symptom_options]
    if chief_complaint:
        symptoms.append(chief_complaint)
    risk, warning, score = analyze_symptoms(patient, symptoms)

    st.success("Assessment completed")
    st.metric("Risk level", risk)
    st.metric("Severity score", score)

    if risk == "High":
        st.error(warning)
    elif risk == "Medium":
        st.warning(warning)
    else:
        st.info(warning)

    st.subheader("Summary")
    st.write(f"Patient {name or 'Unknown'} presents with: {', '.join(symptoms) if symptoms else 'no symptoms recorded'}")

    pdf_bytes = build_pdf_report(patient, symptoms, risk, warning, score)
    st.download_button(
        label="Save report as PDF",
        data=pdf_bytes,
        file_name=f"triage_report_{name or 'patient'}.pdf",
        mime="application/pdf",
    )
