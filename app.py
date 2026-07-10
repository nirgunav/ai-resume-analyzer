from flask import Flask, request, render_template
import PyPDF2
import os
from dotenv import load_dotenv
import google.generativeai as genai
import json

app = Flask(__name__)
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")


def extract_text(file):
    text = ""
    if file.filename.endswith(".pdf"):
        pdf = PyPDF2.PdfReader(file)
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    else:
        text = file.read().decode("utf-8")
    return text


def analyze_resume(resume_text):

    prompt = f"""
    You are a professional ATS Resume Analyzer.

Analyze the resume carefully.

Return ONLY valid JSON.

JSON format:

{{
"ats_score":90,
"summary":"",

"strengths":[
"",
"",
""
],

"weaknesses":[
"",
"",
""
],

"missing_skills":[
"",
"",
""
],

"improvements":[
"",
"",
""
],

"recommended_projects":[
"",
"",
""
],

"interview_questions":[
"",
"",
""
],

"learning_roadmap":[
"",
"",
""
],
"recommended_job_roles": [
        "...",
        "...",
        "..."
    ],

    "keyword_match": [
        "...",
        "...",
        "..."
    ]

}}

Resume:

{resume_text}

Return ONLY JSON.
Do not write markdown.
Do not write explanation.
"""
    try:

        response = model.generate_content(prompt)

        result = response.text.strip()

        # Remove markdown if Gemini returns it
        result = result.replace("```json", "")
        result = result.replace("```", "")
        result = result.strip()
        analysis = json.loads(result)

        print("Gemini Response:")
        print(analysis)

        return analysis

    except Exception as e:
        print("Error:", e)

        return {
            "ats_score": 0,
            "summary": f"Error: {str(e)}",
            "strengths": [],
            "weaknesses": [],
            "missing_skills": [],
            "improvements": [],
            "recommended_projects": [],
            "interview_questions": [],
            "learning_roadmap": [],
            "recommended_job_roles": [],
            "keyword_match": [],
        }


@app.route("/", methods=["GET", "POST"])
def home():
    analysis = None
    if request.method == "POST":
        file = request.files["resume"]
        if file and file.filename != "":
            resume_text = extract_text(file)
            analysis = analyze_resume(resume_text)

    return render_template("index.html", analysis=analysis)


if __name__ == "__main__":
    app.run(debug=True)
