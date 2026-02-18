import os
import time
from flask import Flask, render_template, request, send_file, abort, jsonify
from docx2pdf import convert
import pythoncom
import threading
import fitz  # PyMuPDF
import zipfile
from pypdf import PdfReader, PdfWriter
import markdown
from xhtml2pdf import pisa
from io import BytesIO
import aspose.slides as slides
import base64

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

@app.route('/convert-to-word', methods=['POST'])
def convert_to_word():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and file.filename.endswith('.pdf'):
        filename = file.filename
        pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        docx_filename = filename.replace('.pdf', '.docx')
        docx_path = os.path.join(app.config['DOWNLOAD_FOLDER'], docx_filename)
        
        file.save(pdf_path)
        
        try:
            from pdf2docx import Converter
            cv = Converter(pdf_path)
            cv.convert(docx_path, start=0, end=None)
            cv.close()
            
            return jsonify({'success': True, 'download_url': f'/download/{docx_filename}'})
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    else:
        return jsonify({'error': 'Invalid file type. Please upload a .pdf file.'}), 400

@app.route('/pdf-to-word')
def pdf_to_word():
    return render_template('pdf_to_word.html')

@app.route('/merge-pdfs')
def merge_pdfs():
    return render_template('merge_pdfs.html')

@app.route('/merge', methods=['POST'])
def merge_files():
    if 'files' not in request.files:
        return jsonify({'error': 'No files uploaded'}), 400
    
    files = request.files.getlist('files')
    
    if not files or files[0].filename == '':
        return jsonify({'error': 'No selected files'}), 400
        
    merger = None
    try:
        from pypdf import PdfWriter
        merger = PdfWriter()
        
        merged_filename = f"merged_{int(time.time())}.pdf"
        merged_path = os.path.join(app.config['DOWNLOAD_FOLDER'], merged_filename)
        
        for file in files:
            if file.filename.endswith('.pdf'):
                # Save temp file
                temp_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
                file.save(temp_path)
                merger.append(temp_path)
            else:
                return jsonify({'error': f'Invalid file type: {file.filename}'}), 400
        
        merger.write(merged_path)
        merger.close()
        
        return jsonify({'success': True, 'download_url': f'/download/{merged_filename}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/image-to-pdf')
def image_to_pdf():
    return render_template('image_to_pdf.html')

@app.route('/split-pdf')
def split_pdf_page():
    return render_template('split_pdf.html')

@app.route('/split', methods=['POST'])
def split_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    ranges_str = request.form.get('ranges', '')
    
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    if not ranges_str:
        return jsonify({'error': 'No page ranges provided'}), 400

    try:
        from pypdf import PdfReader, PdfWriter
        
        # Save input file
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(input_path)
        
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        # Parse ranges (e.g., "1, 3-5, 10")
        total_pages = len(reader.pages)
        selected_pages = []
        
        for part in ranges_str.split(','):
            part = part.strip()
            if '-' in part:
                start, end = map(int, part.split('-'))
                # Handle 1-based indexing for users
                for i in range(start, end + 1):
                    if 1 <= i <= total_pages:
                        selected_pages.append(i - 1)
            else:
                try:
                    pageNum = int(part)
                    if 1 <= pageNum <= total_pages:
                        selected_pages.append(pageNum - 1)
                except ValueError:
                    continue
        
        if not selected_pages:
            return jsonify({'error': 'No valid pages selected within the range'}), 400

        for page_idx in selected_pages:
            writer.add_page(reader.pages[page_idx])
            
        split_filename = f"split_{int(time.time())}_{file.filename}"
        split_path = os.path.join(app.config['DOWNLOAD_FOLDER'], split_filename)
        
        with open(split_path, "wb") as f:
            writer.write(f)
            
        return jsonify({'success': True, 'download_url': f'/download/{split_filename}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/images-to-pdf', methods=['POST'])
def images_to_pdf():
    if 'files' not in request.files:
        return jsonify({'error': 'No files uploaded'}), 400
    
    files = request.files.getlist('files')
    
    if not files or files[0].filename == '':
        return jsonify({'error': 'No selected files'}), 400
        
    try:
        from PIL import Image
        
        image_list = []
        for file in files:
            if file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                # Save temp file
                temp_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
                file.save(temp_path)
                
                img = Image.open(temp_path)
                if img.mode == 'RGBA':
                    img = img.convert('RGB')
                image_list.append(img)
            else:
                return jsonify({'error': f'Invalid file type: {file.filename}'}), 400
        
        if not image_list:
             return jsonify({'error': 'No valid images found'}), 400

        merged_filename = f"images_merged_{int(time.time())}.pdf"
        merged_path = os.path.join(app.config['DOWNLOAD_FOLDER'], merged_filename)
        
        image_list[0].save(merged_path, save_all=True, append_images=image_list[1:])
        
        return jsonify({'success': True, 'download_url': f'/download/{merged_filename}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    return send_file(os.path.join(app.config['DOWNLOAD_FOLDER'], filename), as_attachment=True)


@app.route('/pdf-to-images', methods=['POST'])
def convert_pdf_to_images():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    try:
        # Save input file
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(input_path)
        
        doc = fitz.open(input_path)
        image_paths = []
        
        # Base filename for images
        base_name = os.path.splitext(file.filename)[0]
        
        for i, page in enumerate(doc):
            pix = page.get_pixmap()
            image_filename = f"{base_name}_page_{i+1}.png"
            image_path = os.path.join(app.config['DOWNLOAD_FOLDER'], image_filename)
            pix.save(image_path)
            image_paths.append(image_path)
        
        doc.close()
        
        if len(image_paths) == 1:
            return jsonify({'success': True, 'download_url': f'/download/{os.path.basename(image_paths[0])}'})
        else:
            # Create zip file for multiple images
            zip_filename = f"{base_name}_images.zip"
            zip_path = os.path.join(app.config['DOWNLOAD_FOLDER'], zip_filename)
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for img_path in image_paths:
                    zipf.write(img_path, os.path.basename(img_path))
            
            return jsonify({'success': True, 'download_url': f'/download/{zip_filename}'})
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/pdf-to-image')
def pdf_to_image_page():
    return render_template('pdf_to_image.html')

@app.route('/compress-pdf')
def compress_pdf_page():
    return render_template('compress_pdf.html')

@app.route('/compress', methods=['POST'])
def compress_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    try:
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(input_path)
        
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        for page in reader.pages:
            writer.add_page(page)
            
        # Add compression
        for page in writer.pages:
            page.compress_content_streams()  # This can reduce size
            
        compress_filename = f"compressed_{file.filename}"
        compress_path = os.path.join(app.config['DOWNLOAD_FOLDER'], compress_filename)
        
        with open(compress_path, "wb") as f:
            writer.write(f)
            
        return jsonify({'success': True, 'download_url': f'/download/{compress_filename}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/protect-pdf')
def protect_pdf_page():
    return render_template('protect_pdf.html')

@app.route('/protect', methods=['POST'])
def protect_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    password = request.form.get('password', '')
    
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if not password:
        return jsonify({'error': 'Password is required'}), 400
        
    try:
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(input_path)
        
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        for page in reader.pages:
            writer.add_page(page)
            
        writer.encrypt(password)
        
        protected_filename = f"protected_{file.filename}"
        protected_path = os.path.join(app.config['DOWNLOAD_FOLDER'], protected_filename)
        
        with open(protected_path, "wb") as f:
            writer.write(f)
            
        return jsonify({'success': True, 'download_url': f'/download/{protected_filename}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/rotate-pdf')
def rotate_pdf_page():
    return render_template('rotate_pdf.html')

@app.route('/rotate', methods=['POST'])
def rotate_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    angle = int(request.form.get('angle', 90))
    
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    try:
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(input_path)
        
        reader = PdfReader(input_path)
        writer = PdfWriter()
        
        for page in reader.pages:
            page.rotate(angle)
            writer.add_page(page)
            
        rotated_filename = f"rotated_{angle}_{file.filename}"
        rotated_path = os.path.join(app.config['DOWNLOAD_FOLDER'], rotated_filename)
        
        with open(rotated_path, "wb") as f:
            writer.write(f)
            
        return jsonify({'success': True, 'download_url': f'/download/{rotated_filename}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/watermark-pdf')
def watermark_pdf_page():
    return render_template('watermark_pdf.html')

@app.route('/watermark', methods=['POST'])
def watermark_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    text = request.form.get('text', 'CONFIDENTIAL')
    
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    try:
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(input_path)
        
        doc = fitz.open(input_path)
        
        for page in doc:
            # Calculate center
            rect = page.rect
            center = fitz.Point(rect.width / 2, rect.height / 2)
            
            # Calculate base text length and starting point for centered text
            text_length = fitz.get_text_length(text, fontname="helv", fontsize=50)
            
            # Start point (centered horizontally, vertically aligned) before rotation
            start_x = center.x - (text_length / 2)
            start_y = center.y + (50 / 4) # Adjust for vertical centering (approx)
            
            p = fitz.Point(start_x, start_y)
            
            # Create a rotation matrix for 45 degrees
            mat = fitz.Matrix(-45) # Negative for counter-clockwise visual rotation
            
            # Add text with morph parameter to rotate around center
            page.insert_text(
                p,
                text,
                fontsize=50,
                fontname="helv",
                fontfile=None,
                color=(0.5, 0.5, 0.5),
                fill_opacity=0.3,
                rotate=0, # Rotation handled by morph
                morph=(center, mat) # Rotate around center point
            )
            
        watermarked_filename = f"watermarked_{file.filename}"
        watermarked_path = os.path.join(app.config['DOWNLOAD_FOLDER'], watermarked_filename)
        
        doc.save(watermarked_path)
        doc.close()
            
        return jsonify({'success': True, 'download_url': f'/download/{watermarked_filename}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/md-to-pdf')
def md_to_pdf_page():
    return render_template('md_to_pdf.html')

@app.route('/convert-md', methods=['POST'])
def convert_md_to_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    try:
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(input_path)
        
        # Read Markdown content
        with open(input_path, 'r', encoding='utf-8') as f:
            md_content = f.read()
            
        # Convert to HTML
        html_content = markdown.markdown(md_content)
        
        # Add basic styling for PDF
        styled_html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Helvetica, sans-serif; padding: 20px; }}
                h1 {{ color: #333; }}
                code {{ background: #f4f4f4; padding: 2px 5px; border-radius: 3px; font-family: monospace; }}
                pre {{ background: #f4f4f4; padding: 10px; border-radius: 5px; }}
                blockquote {{ border-left: 4px solid #ddd; padding-left: 10px; color: #666; }}
            </style>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """
        
        # Convert HTML to PDF
        pdf_filename = f"converted_{os.path.splitext(file.filename)[0]}.pdf"
        pdf_path = os.path.join(app.config['DOWNLOAD_FOLDER'], pdf_filename)
        
        with open(pdf_path, "wb") as pdf_file:
            pisa_status = pisa.CreatePDF(styled_html, dest=pdf_file)
            
        if pisa_status.err:
            return jsonify({'error': 'PDF generation failed'}), 500
            
        return jsonify({'success': True, 'download_url': f'/download/{pdf_filename}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/key-to-ppt')
def key_to_ppt_page():
    return render_template('key_to_ppt.html')

@app.route('/convert-key', methods=['POST'])
def convert_key_to_ppt():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    try:
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(input_path)
        
        # Load Keynote file
        presentation = slides.Presentation(input_path)
        
        # Generate output filename
        ppt_filename = f"converted_{os.path.splitext(file.filename)[0]}.pptx"
        ppt_path = os.path.join(app.config['DOWNLOAD_FOLDER'], ppt_filename)
        
        # Save as PPTX
        presentation.save(ppt_path, slides.export.SaveFormat.PPTX)
            
        return jsonify({'success': True, 'download_url': f'/download/{ppt_filename}'})
        
    except Exception as e:
        # Aspose might throw specific exceptions, catch them broadly for now
        return jsonify({'error': f"Conversion failed: {str(e)}"}), 500


@app.route('/organize-pdf')
def organize_pdf_page():
    return render_template('organize_pdf.html')

@app.route('/organize-upload', methods=['POST'])
def organize_upload():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
        
    try:
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(input_path)
        
        # Open PDF and render pages as images
        doc = fitz.open(input_path)
        pages = []
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            pix = page.get_pixmap(matrix=fitz.Matrix(0.2, 0.2)) # Low res for thumbnail
            img_data = pix.tobytes("png")
            pages.append(base64.b64encode(img_data).decode('utf-8'))
            
        doc.close()
            
        return jsonify({'pages': pages, 'filename': file.filename})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/organize-save', methods=['POST'])
def organize_save():
    try:
        data = request.json
        filename = data.get('filename')
        order = data.get('order') # List of indices
        
        if not filename or not order:
            return jsonify({'error': 'Missing data'}), 400
            
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Reconstruct PDF
        doc = fitz.open(input_path)
        new_doc = fitz.open()
        
        for page_idx in order:
            new_doc.insert_pdf(doc, from_page=page_idx, to_page=page_idx)
            
        output_filename = f"organized_{filename}"
        output_path = os.path.join(app.config['DOWNLOAD_FOLDER'], output_filename)
        
        new_doc.save(output_path)
        doc.close()
        new_doc.close()
        
        return jsonify({'success': True, 'download_url': f'/download/{output_filename}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
