import os
import time
from flask import Flask, render_template, request, send_file, abort, jsonify
from docx2pdf import convert
import pythoncom
import threading

app = Flask(__name__)

# Configure upload and download folders
UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
DOWNLOAD_FOLDER = os.path.join(os.getcwd(), 'downloads')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['DOWNLOAD_FOLDER'] = DOWNLOAD_FOLDER

def convert_to_pdf(docx_path, pdf_path):
    try:
        # Initialize COM for the thread (required for docx2pdf on Windows)
        pythoncom.CoInitialize()
        convert(docx_path, pdf_path)
    finally:
        pythoncom.CoUninitialize()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/convert', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and file.filename.endswith('.docx'):
        filename = file.filename
        docx_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        pdf_filename = filename.replace('.docx', '.pdf')
        pdf_path = os.path.join(app.config['DOWNLOAD_FOLDER'], pdf_filename)
        
        file.save(docx_path)
        
        try:
            # Initialize COM for this thread (required for docx2pdf on Windows)
            pythoncom.CoInitialize()
            try:
                convert(docx_path, pdf_path)
            finally:
                pythoncom.CoUninitialize()
            
            return jsonify({'success': True, 'download_url': f'/download/{pdf_filename}'})
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    else:
        return jsonify({'error': 'Invalid file type. Please upload a .docx file.'}), 400

@app.route('/download/<filename>')
def download_file(filename):
    return send_file(os.path.join(app.config['DOWNLOAD_FOLDER'], filename), as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
