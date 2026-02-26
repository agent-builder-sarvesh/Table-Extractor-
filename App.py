import os
from werkzeug.utils import secure_filename
from flask import Flask, request, render_template
import pdfplumber
import pandas as pd

UPLOAD_FOLDER = './static/uploads'
ALLOWED_EXTENSIONS = {'pdf'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.secret_key = "secret key"

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def extract(pdf_path):
    tables = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_tables = page.extract_tables()   # more powerful
            for table in page_tables:
                df = pd.DataFrame(table)
                df.columns = df.iloc[0]
                df = df[1:].reset_index(drop=True)
                tables.append(df)
    return tables


@app.route('/')
def home():
    return render_template('home.html')


@app.route('/extract_table', methods=['POST'])
def extract_table():
    if 'file' not in request.files:
        return render_template('home.html', error="No file uploaded")

    file = request.files['file']

    if file.filename == '':
        return render_template('home.html', error="No file selected")

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        tables = extract(filepath)

        print("Tables found:", len(tables))   # DEBUG

        if not tables:
            return render_template('home.html', error="No tables found in PDF")

        tables_html = [
            table.to_html(classes='table table-bordered', index=False)
            for table in tables
        ]

        # Optional: delete file after processing
        os.remove(filepath)

        return render_template('home.html', tables=tables_html)

    return render_template('home.html', error="Only PDF files allowed")


if __name__ == '__main__':
    app.run(debug=True, port=5300)