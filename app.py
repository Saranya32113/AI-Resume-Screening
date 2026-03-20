from flask import Flask, render_template, request
import os
from PyPDF2 import PdfReader
from utils import process_resumes

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def extract_text(file_path):
    text = ""
    reader = PdfReader(file_path)
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()
    return text

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        job_desc = request.form["job_desc"]
        files = request.files.getlist("resumes")

        resume_texts = []
        file_names = []

        for file in files:
            if file.filename != "":
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
                file.save(filepath)
                text = extract_text(filepath)
                resume_texts.append(text)
                file_names.append(file.filename)

        if not resume_texts:
            return "No resumes uploaded properly"

        results = process_resumes(job_desc, resume_texts)

        return render_template("index.html", results=results, file_names=file_names)

    return render_template("index.html", results=None)
    
if __name__ == "__main__":
    app.run(debug=True)