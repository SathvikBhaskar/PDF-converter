import os
import time
import uuid
import logging
import subprocess
import tempfile
from flask import Flask, render_template, request, send_file, abort, jsonify, session, redirect, url_for
import pymupdf as fitz
import zipfile
from pypdf import PdfReader, PdfWriter
import markdown
from xhtml2pdf import pisa
from io import BytesIO
import base64
from authlib.integrations.flask_client import OAuth
import database

# ---------------------------------------------------------------------------
# App Configuration
# ---------------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-fallback-key-change-me')

# ProxyFix for Render (ensures HTTPS works with OAuth)
from werkzeug.middleware.proxy_fix import ProxyFix
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Production security settings
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB upload limit

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database Initialization
database.init_db()

# ---------------------------------------------------------------------------
# OAuth Configuration (reads from environment variables)
# ---------------------------------------------------------------------------
oauth = OAuth(app)

_google_client_id = os.environ.get('GOOGLE_CLIENT_ID')
_google_client_secret = os.environ.get('GOOGLE_CLIENT_SECRET')

if _google_client_id and _google_client_secret:
    google = oauth.register(
        name='google',
        client_id=_google_client_id,
        client_secret=_google_client_secret,
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
        client_kwargs={'scope': 'openid email profile'},
    )
    OAUTH_CONFIGURED = True
    logger.info("Google OAuth configured successfully.")
else:
    google = None
    OAUTH_CONFIGURED = False
    logger.warning("Google OAuth NOT configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET env vars.")

# ---------------------------------------------------------------------------
# File Directories (use /tmp on ephemeral hosts like Render)
# ---------------------------------------------------------------------------
UPLOAD_FOLDER = os.path.join(tempfile.gettempdir(), 'easypdf_uploads')
DOWNLOAD_FOLDER = os.path.join(tempfile.gettempdir(), 'easypdf_downloads')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['DOWNLOAD_FOLDER'] = DOWNLOAD_FOLDER

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_client_ip():
    """Get real client IP behind reverse proxies."""
    forwarded = request.headers.get('X-Forwarded-For')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.remote_addr


def safe_filename(original_filename):
    """Generate a unique filename to prevent collisions."""
    ext = os.path.splitext(original_filename)[1].lower()
    return f"{uuid.uuid4().hex}{ext}"


def cleanup_file(path):
    """Safely delete a file."""
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError as e:
        logger.warning(f"Cleanup failed for {path}: {e}")


def check_limit():
    """
    Checks if the user is allowed to perform a conversion.
    Returns: None if allowed, or a JSON error response if blocked.
    """
    if 'user' in session:
        return None  # Unlimited access for logged-in users

    ip_address = get_client_ip()

    try:
        allowed = database.check_usage_limit(ip_address)
        if not allowed:
            return jsonify({'error': 'Daily limit reached. Please login with Google for unlimited access.'}), 403
        return None
    except Exception as e:
        logger.error(f"Database error in check_limit: {e}")
        return jsonify({'error': 'Service temporarily unavailable'}), 500


def limit_required(f):
    """Decorator to enforce usage limits on conversion routes."""
    def wrapper(*args, **kwargs):
        error_resp = check_limit()
        if error_resp:
            return error_resp
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper


# ---------------------------------------------------------------------------
# Context Processor — injects 'user' into all templates
# ---------------------------------------------------------------------------
@app.context_processor
def inject_user():
    return dict(user=session.get('user'))


# ---------------------------------------------------------------------------
# Auth Routes
# ---------------------------------------------------------------------------
@app.route('/login')
def login():
    if not OAUTH_CONFIGURED:
        return jsonify({'error': 'Google OAuth not configured on this server.'}), 501
    redirect_uri = url_for('auth_callback', _external=True)
    return google.authorize_redirect(redirect_uri)


@app.route('/auth/callback')
def auth_callback():
    if not OAUTH_CONFIGURED:
        return redirect('/')
    try:
        token = google.authorize_access_token()
        user_info = token.get('userinfo')
        if user_info:
            session['user'] = {
                'id': user_info.get('sub'),
                'email': user_info.get('email'),
                'name': user_info.get('name'),
                'picture': user_info.get('picture'),
            }
            database.create_or_update_user(
                user_info.get('sub'),
                user_info.get('email'),
                user_info.get('name'),
                user_info.get('picture'),
            )
            logger.info(f"User logged in: {user_info.get('email')}")
    except Exception as e:
        logger.error(f"OAuth callback error: {e}")
    return redirect('/')


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')


# ---------------------------------------------------------------------------
# Page Routes
# ---------------------------------------------------------------------------
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/word-to-pdf')
def word_to_pdf():
    return render_template('word_to_pdf.html')


@app.route('/ppt-to-pdf')
def ppt_to_pdf():
    return render_template('ppt_to_pdf.html')


@app.route('/pdf-to-word')
def pdf_to_word():
    return render_template('pdf_to_word.html')


@app.route('/merge-pdfs')
def merge_pdfs():
    return render_template('merge_pdfs.html')


@app.route('/image-to-pdf')
def image_to_pdf():
    return render_template('image_to_pdf.html')


@app.route('/split-pdf')
def split_pdf_page():
    return render_template('split_pdf.html')


@app.route('/pdf-to-image')
def pdf_to_image_page():
    return render_template('pdf_to_image.html')


@app.route('/compress-pdf')
def compress_pdf_page():
    return render_template('compress_pdf.html')


@app.route('/protect-pdf')
def protect_pdf_page():
    return render_template('protect_pdf.html')


@app.route('/unlock-pdf')
def unlock_pdf_page():
    return render_template('unlock_pdf.html')


@app.route('/rotate-pdf')
def rotate_pdf_page():
    return render_template('rotate_pdf.html')


@app.route('/watermark-pdf')
def watermark_pdf_page():
    return render_template('watermark_pdf.html')


@app.route('/md-to-pdf')
def md_to_pdf_page():
    return render_template('md_to_pdf.html')


@app.route('/organize-pdf')
def organize_pdf_page():
    return render_template('organize_pdf.html')


# ---------------------------------------------------------------------------
# Conversion Routes
# ---------------------------------------------------------------------------

@app.route('/convert', methods=['POST'])
@limit_required
def upload_file():
    """Word to PDF using LibreOffice headless."""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if not file.filename.lower().endswith('.docx'):
        return jsonify({'error': 'Invalid file type. Please upload a .docx file.'}), 400

    input_name = safe_filename(file.filename)
    docx_path = os.path.join(app.config['UPLOAD_FOLDER'], input_name)
    file.save(docx_path)

    try:
        import sys
        if sys.platform == 'win32' and not os.environ.get('RENDER'):
            raise FileNotFoundError("Force Windows fallback to docx2pdf")
        
        import tempfile
        profile_dir = tempfile.mkdtemp(prefix="soffice_profile_")

        # Use LibreOffice headless for DOCX → PDF conversion
        result = subprocess.run(
            ['soffice', f'-env:UserInstallation=file://{profile_dir.replace(os.sep, "/")}', '--headless', '--convert-to', 'pdf', '--outdir',
             app.config['DOWNLOAD_FOLDER'], docx_path],
            capture_output=True, text=True, timeout=120
        )
        
        # Cleanup isolated profile
        if os.path.exists(profile_dir):
            import shutil
            shutil.rmtree(profile_dir, ignore_errors=True)

        if result.returncode != 0:
            logger.error(f"LibreOffice error: {result.stderr}")
            return jsonify({'error': 'Conversion failed. Please try again.'}), 500

        pdf_filename = input_name.replace('.docx', '.pdf')
        pdf_path = os.path.join(app.config['DOWNLOAD_FOLDER'], pdf_filename)

        if not os.path.exists(pdf_path):
            return jsonify({'error': 'Conversion produced no output.'}), 500

        cleanup_file(docx_path)
        return jsonify({'success': True, 'download_url': f'/download/{pdf_filename}'})
    except subprocess.TimeoutExpired:
        cleanup_file(docx_path)
        return jsonify({'error': 'Conversion timed out. File may be too large.'}), 500
    except FileNotFoundError:
        # Fallback to docx2pdf for local Windows development
        try:
            from docx2pdf import convert as docx_convert
            import pythoncom
            pythoncom.CoInitialize()
            
            pdf_filename = input_name.replace('.docx', '.pdf')
            pdf_path = os.path.join(app.config['DOWNLOAD_FOLDER'], pdf_filename)
            
            docx_convert(docx_path, pdf_path)
            
            if not os.path.exists(pdf_path):
                raise Exception("Conversion produced no output.")
                
            cleanup_file(docx_path)
            return jsonify({'success': True, 'download_url': f'/download/{pdf_filename}'})
        except ImportError:
            cleanup_file(docx_path)
            return jsonify({'error': 'LibreOffice is not installed on this server, and docx2pdf fallback is unavailable.'}), 500
        except Exception as fallback_e:
            cleanup_file(docx_path)
            logger.error(f"Fallback docx2pdf error: {fallback_e}")
            return jsonify({'error': f'LibreOffice missing, and fallback failed: {str(fallback_e)}'}), 500
    except Exception as e:
        cleanup_file(docx_path)
        logger.error(f"Word to PDF error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/convert-ppt', methods=['POST'])
@limit_required
def convert_ppt_to_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if not file.filename.lower().endswith(('.ppt', '.pptx')):
        return jsonify({'error': 'Invalid file type. Please upload a .ppt or .pptx file.'}), 400

    input_name = safe_filename(file.filename)
    ppt_path = os.path.join(app.config['UPLOAD_FOLDER'], input_name)
    file.save(ppt_path)

    try:
        import sys
        if sys.platform == 'win32' and not os.environ.get('RENDER'):
            raise FileNotFoundError("Force Windows fallback to win32com")

        import tempfile
        profile_dir = tempfile.mkdtemp(prefix="soffice_profile_")

        # 1. Use LibreOffice headless for PPT → PDF conversion (Linux/Render default)
        result = subprocess.run(
            ['soffice', f'-env:UserInstallation=file://{profile_dir.replace(os.sep, "/")}', '--headless', '--convert-to', 'pdf', '--outdir',
             app.config['DOWNLOAD_FOLDER'], ppt_path],
            capture_output=True, text=True, timeout=120
        )

        # Cleanup isolated profile
        if os.path.exists(profile_dir):
            import shutil
            shutil.rmtree(profile_dir, ignore_errors=True)

        if result.returncode != 0:
            logger.error(f"LibreOffice error: {result.stderr}")
            return jsonify({'error': 'Conversion failed. Please try again.'}), 500

        pdf_filename = os.path.splitext(input_name)[0] + '.pdf'
        pdf_path = os.path.join(app.config['DOWNLOAD_FOLDER'], pdf_filename)

        if not os.path.exists(pdf_path):
            return jsonify({'error': 'Conversion produced no output.'}), 500

        cleanup_file(ppt_path)
        return jsonify({'success': True, 'download_url': f'/download/{pdf_filename}'})
    except subprocess.TimeoutExpired:
        cleanup_file(ppt_path)
        return jsonify({'error': 'Conversion timed out. File may be too large.'}), 500
    except FileNotFoundError:
        # 2. Fallback to Windows COM (PowerPoint) if LibreOffice isn't installed locally
        try:
            import win32com.client
            import pythoncom
            pythoncom.CoInitialize()

            powerpoint = win32com.client.Dispatch("PowerPoint.Application")
            pdf_filename = os.path.splitext(input_name)[0] + '.pdf'
            pdf_path = os.path.join(app.config['DOWNLOAD_FOLDER'], pdf_filename)
            
            # Open presentation without seeing app
            presentation = powerpoint.Presentations.Open(ppt_path, WithWindow=False)
            presentation.SaveAs(pdf_path, 32) # 32 is ppSaveAsPDF
            presentation.Close()
            powerpoint.Quit()

            if not os.path.exists(pdf_path):
                raise Exception("Conversion produced no output.")

            cleanup_file(ppt_path)
            return jsonify({'success': True, 'download_url': f'/download/{pdf_filename}'})
        except ImportError:
            cleanup_file(ppt_path)
            return jsonify({'error': 'LibreOffice is not installed, and win32com fallback is unavailable.'}), 500
        except Exception as fallback_e:
            cleanup_file(ppt_path)
            logger.error(f"Fallback PowerPoint COM error: {fallback_e}")
            return jsonify({'error': f'LibreOffice missing, and fallback failed: {str(fallback_e)}'}), 500
    except Exception as e:
        cleanup_file(ppt_path)
        logger.error(f"PPT to PDF error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/convert-to-word', methods=['POST'])
@limit_required
def convert_to_word():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Invalid file type. Please upload a .pdf file.'}), 400

    input_name = safe_filename(file.filename)
    pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], input_name)
    docx_filename = input_name.replace('.pdf', '.docx')
    docx_path = os.path.join(app.config['DOWNLOAD_FOLDER'], docx_filename)

    file.save(pdf_path)

    try:
        from pdf2docx import Converter
        cv = Converter(pdf_path)
        cv.convert(docx_path, start=0, end=None)
        cv.close()

        cleanup_file(pdf_path)
        return jsonify({'success': True, 'download_url': f'/download/{docx_filename}'})
    except Exception as e:
        cleanup_file(pdf_path)
        logger.error(f"PDF to Word error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/merge', methods=['POST'])
@limit_required
def merge_files():
    if 'files' not in request.files:
        return jsonify({'error': 'No files uploaded'}), 400

    files = request.files.getlist('files')

    if not files or files[0].filename == '':
        return jsonify({'error': 'No selected files'}), 400

    saved_paths = []
    try:
        merger = PdfWriter()

        merged_filename = f"merged_{uuid.uuid4().hex[:8]}.pdf"
        merged_path = os.path.join(app.config['DOWNLOAD_FOLDER'], merged_filename)

        for file in files:
            if file.filename.lower().endswith('.pdf'):
                temp_name = safe_filename(file.filename)
                temp_path = os.path.join(app.config['UPLOAD_FOLDER'], temp_name)
                file.save(temp_path)
                saved_paths.append(temp_path)
                merger.append(temp_path)
            else:
                return jsonify({'error': f'Invalid file type: {file.filename}'}), 400

        merger.write(merged_path)
        merger.close()

        for p in saved_paths:
            cleanup_file(p)
        return jsonify({'success': True, 'download_url': f'/download/{merged_filename}'})

    except Exception as e:
        for p in saved_paths:
            cleanup_file(p)
        logger.error(f"Merge error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/split', methods=['POST'])
@limit_required
def split_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    ranges_str = request.form.get('ranges', '')

    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if not ranges_str:
        return jsonify({'error': 'No page ranges provided'}), 400

    input_name = safe_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], input_name)
    file.save(input_path)

    try:
        reader = PdfReader(input_path)
        writer = PdfWriter()

        total_pages = len(reader.pages)
        selected_pages = []

        for part in ranges_str.split(','):
            part = part.strip()
            if '-' in part:
                start, end = map(int, part.split('-'))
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
            cleanup_file(input_path)
            return jsonify({'error': 'No valid pages selected within the range'}), 400

        for page_idx in selected_pages:
            writer.add_page(reader.pages[page_idx])

        split_filename = f"split_{uuid.uuid4().hex[:8]}.pdf"
        split_path = os.path.join(app.config['DOWNLOAD_FOLDER'], split_filename)

        with open(split_path, "wb") as f:
            writer.write(f)

        cleanup_file(input_path)
        return jsonify({'success': True, 'download_url': f'/download/{split_filename}'})

    except Exception as e:
        cleanup_file(input_path)
        logger.error(f"Split error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/images-to-pdf', methods=['POST'])
@limit_required
def images_to_pdf():
    if 'files' not in request.files:
        return jsonify({'error': 'No files uploaded'}), 400

    files = request.files.getlist('files')

    if not files or files[0].filename == '':
        return jsonify({'error': 'No selected files'}), 400

    saved_paths = []
    try:
        from PIL import Image

        image_list = []
        for file in files:
            if file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                temp_name = safe_filename(file.filename)
                temp_path = os.path.join(app.config['UPLOAD_FOLDER'], temp_name)
                file.save(temp_path)
                saved_paths.append(temp_path)

                img = Image.open(temp_path)
                if img.mode == 'RGBA':
                    img = img.convert('RGB')
                image_list.append(img)
            else:
                return jsonify({'error': f'Invalid file type: {file.filename}'}), 400

        if not image_list:
            return jsonify({'error': 'No valid images found'}), 400

        merged_filename = f"images_{uuid.uuid4().hex[:8]}.pdf"
        merged_path = os.path.join(app.config['DOWNLOAD_FOLDER'], merged_filename)

        image_list[0].save(merged_path, save_all=True, append_images=image_list[1:])

        for p in saved_paths:
            cleanup_file(p)
        return jsonify({'success': True, 'download_url': f'/download/{merged_filename}'})

    except Exception as e:
        for p in saved_paths:
            cleanup_file(p)
        logger.error(f"Images to PDF error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/pdf-to-images', methods=['POST'])
@limit_required
def convert_pdf_to_images():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    input_name = safe_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], input_name)
    file.save(input_path)

    try:
        doc = fitz.open(input_path)
        image_paths = []

        base_id = uuid.uuid4().hex[:8]

        for i, page in enumerate(doc):
            pix = page.get_pixmap()
            image_filename = f"{base_id}_page_{i+1}.png"
            image_path = os.path.join(app.config['DOWNLOAD_FOLDER'], image_filename)
            pix.save(image_path)
            image_paths.append(image_path)

        doc.close()
        cleanup_file(input_path)

        if len(image_paths) == 1:
            return jsonify({'success': True, 'download_url': f'/download/{os.path.basename(image_paths[0])}'})
        else:
            zip_filename = f"{base_id}_images.zip"
            zip_path = os.path.join(app.config['DOWNLOAD_FOLDER'], zip_filename)
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for img_path in image_paths:
                    zipf.write(img_path, os.path.basename(img_path))

            # Clean up individual images after zipping
            for img_path in image_paths:
                cleanup_file(img_path)

            return jsonify({'success': True, 'download_url': f'/download/{zip_filename}'})

    except Exception as e:
        cleanup_file(input_path)
        logger.error(f"PDF to Images error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/compress', methods=['POST'])
@limit_required
def compress_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    quality = request.form.get('quality', 'recommended')

    quality_settings = {
        'low':         {'dpi': 200, 'image_quality': 90},
        'recommended': {'dpi': 150, 'image_quality': 75},
        'high':        {'dpi': 100, 'image_quality': 55},
        'maximum':     {'dpi': 72,  'image_quality': 35},
    }
    settings = quality_settings.get(quality, quality_settings['recommended'])

    input_name = safe_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], input_name)
    file.save(input_path)

    try:
        original_size = os.path.getsize(input_path)
        compress_filename = f"compressed_{uuid.uuid4().hex[:8]}.pdf"
        compress_path = os.path.join(app.config['DOWNLOAD_FOLDER'], compress_filename)

        # --- Method 1: Structure-preserving (fast — garbage collection + deflation) ---
        doc = fitz.open(input_path)
        page_count = len(doc)
        doc.save(compress_path, garbage=4, deflate=True, clean=True)
        doc.close()
        compressed_size = os.path.getsize(compress_path)

        # --- Method 2: Re-render pages at target DPI (for recommended/high/maximum) ---
        max_pages = 50 if quality == 'recommended' else 30
        if quality != 'low' and page_count <= max_pages:
            render_path = compress_path + '.render'
            try:
                doc = fitz.open(input_path)
                new_doc = fitz.open()

                for page in doc:
                    rect = page.rect
                    mat = fitz.Matrix(settings['dpi'] / 72, settings['dpi'] / 72)
                    pix = page.get_pixmap(matrix=mat, alpha=False)
                    img_data = pix.tobytes("jpeg", jpg_quality=settings['image_quality'])
                    new_page = new_doc.new_page(width=rect.width, height=rect.height)
                    new_page.insert_image(rect, stream=img_data)

                new_doc.save(render_path, garbage=4, deflate=True)
                render_size = os.path.getsize(render_path)
                new_doc.close()
                doc.close()

                # Use whichever method produced a smaller file
                if render_size < compressed_size:
                    os.replace(render_path, compress_path)
                    compressed_size = render_size
                else:
                    cleanup_file(render_path)
            except Exception as re_err:
                logger.warning(f"Re-render compression skipped: {re_err}")
                if os.path.exists(render_path):
                    cleanup_file(render_path)

        # If compression made the file LARGER, fall back to original
        if compressed_size >= original_size:
            import shutil
            shutil.copy2(input_path, compress_path)
            compressed_size = original_size
            reduction = 0
        else:
            reduction = round((1 - compressed_size / original_size) * 100, 1)

        cleanup_file(input_path)
        return jsonify({
            'success': True,
            'download_url': f'/download/{compress_filename}',
            'original_size': original_size,
            'compressed_size': compressed_size,
            'reduction': reduction
        })

    except Exception as e:
        cleanup_file(input_path)
        logger.error(f"Compress error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/protect', methods=['POST'])
@limit_required
def protect_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    password = request.form.get('password', '')

    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if not password:
        return jsonify({'error': 'Password is required'}), 400

    input_name = safe_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], input_name)
    file.save(input_path)

    try:
        reader = PdfReader(input_path)
        writer = PdfWriter()

        for page in reader.pages:
            writer.add_page(page)

        writer.encrypt(password)

        protected_filename = f"protected_{uuid.uuid4().hex[:8]}.pdf"
        protected_path = os.path.join(app.config['DOWNLOAD_FOLDER'], protected_filename)

        with open(protected_path, "wb") as f:
            writer.write(f)

        cleanup_file(input_path)
        return jsonify({'success': True, 'download_url': f'/download/{protected_filename}'})

    except Exception as e:
        cleanup_file(input_path)
        logger.error(f"Protect error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/unlock', methods=['POST'])
@limit_required
def unlock_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    password = request.form.get('password', '')

    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if not password:
        return jsonify({'error': 'Password is required to unlock the PDF'}), 400

    input_name = safe_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], input_name)
    file.save(input_path)

    try:
        reader = PdfReader(input_path)

        if not reader.is_encrypted:
            cleanup_file(input_path)
            return jsonify({'error': 'This PDF is not password-protected.'}), 400

        decrypt_result = reader.decrypt(password)

        if decrypt_result == 0:
            cleanup_file(input_path)
            return jsonify({'error': 'Incorrect password. Please try again.'}), 400

        writer = PdfWriter()

        for page in reader.pages:
            writer.add_page(page)

        unlocked_filename = f"unlocked_{uuid.uuid4().hex[:8]}.pdf"
        unlocked_path = os.path.join(app.config['DOWNLOAD_FOLDER'], unlocked_filename)

        with open(unlocked_path, "wb") as f:
            writer.write(f)

        cleanup_file(input_path)
        return jsonify({'success': True, 'download_url': f'/download/{unlocked_filename}'})

    except Exception as e:
        cleanup_file(input_path)
        logger.error(f"Unlock error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/rotate', methods=['POST'])
@limit_required
def rotate_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    angle = int(request.form.get('angle', 90))

    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    input_name = safe_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], input_name)
    file.save(input_path)

    try:
        reader = PdfReader(input_path)
        writer = PdfWriter()

        for page in reader.pages:
            page.rotate(angle)
            writer.add_page(page)

        rotated_filename = f"rotated_{uuid.uuid4().hex[:8]}.pdf"
        rotated_path = os.path.join(app.config['DOWNLOAD_FOLDER'], rotated_filename)

        with open(rotated_path, "wb") as f:
            writer.write(f)

        cleanup_file(input_path)
        return jsonify({'success': True, 'download_url': f'/download/{rotated_filename}'})

    except Exception as e:
        cleanup_file(input_path)
        logger.error(f"Rotate error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/watermark', methods=['POST'])
@limit_required
def watermark_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    text = request.form.get('text', 'CONFIDENTIAL')

    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    input_name = safe_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], input_name)
    file.save(input_path)

    try:
        doc = fitz.open(input_path)

        for page in doc:
            rect = page.rect
            center = fitz.Point(rect.width / 2, rect.height / 2)

            text_length = fitz.get_text_length(text, fontname="helv", fontsize=50)

            start_x = center.x - (text_length / 2)
            start_y = center.y + (50 / 4)

            p = fitz.Point(start_x, start_y)
            mat = fitz.Matrix(-45)

            page.insert_text(
                p, text,
                fontsize=50, fontname="helv", fontfile=None,
                color=(0.5, 0.5, 0.5), fill_opacity=0.3,
                rotate=0, morph=(center, mat)
            )

        watermarked_filename = f"watermarked_{uuid.uuid4().hex[:8]}.pdf"
        watermarked_path = os.path.join(app.config['DOWNLOAD_FOLDER'], watermarked_filename)

        doc.save(watermarked_path)
        doc.close()

        cleanup_file(input_path)
        return jsonify({'success': True, 'download_url': f'/download/{watermarked_filename}'})

    except Exception as e:
        cleanup_file(input_path)
        logger.error(f"Watermark error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/convert-md', methods=['POST'])
@limit_required
def convert_md_to_pdf():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if not file or file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    input_name = safe_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], input_name)
    file.save(input_path)

    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            md_content = f.read()

        html_content = markdown.markdown(md_content)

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

        pdf_filename = f"converted_{uuid.uuid4().hex[:8]}.pdf"
        pdf_path = os.path.join(app.config['DOWNLOAD_FOLDER'], pdf_filename)

        with open(pdf_path, "wb") as pdf_file:
            pisa_status = pisa.CreatePDF(styled_html, dest=pdf_file)

        if pisa_status.err:
            cleanup_file(input_path)
            return jsonify({'error': 'PDF generation failed'}), 500

        cleanup_file(input_path)
        return jsonify({'success': True, 'download_url': f'/download/{pdf_filename}'})

    except Exception as e:
        cleanup_file(input_path)
        logger.error(f"MD to PDF error: {e}")
        return jsonify({'error': str(e)}), 500


# ---------------------------------------------------------------------------
# Organize PDF (two-step: upload thumbnails, then save reorder)
# ---------------------------------------------------------------------------

MAX_ORGANIZER_PAGES = 50


def open_organizer_pdf():
    upload = request.files.get('file')
    if not upload or not upload.filename.lower().endswith('.pdf'):
        raise ValueError('Choose a PDF file.')
    try:
        doc = fitz.open(stream=upload.read(), filetype='pdf')
    except (RuntimeError, ValueError) as exc:
        raise ValueError('This file could not be read as a PDF.') from exc
    if not doc.is_pdf or doc.needs_pass or not 1 <= len(doc) <= MAX_ORGANIZER_PAGES:
        doc.close()
        raise ValueError(f'Choose an unencrypted PDF with 1 to {MAX_ORGANIZER_PAGES} pages.')
    return doc


@app.route('/organize-sample')
def organize_sample():
    """Return a synthetic, three-page PDF for trying the organizer."""
    with fitz.open() as doc:
        for number, label, color in (
            (1, 'Cover', (0.18, 0.30, 0.70)),
            (2, 'Notes', (0.49, 0.27, 0.66)),
            (3, 'Summary', (0.06, 0.49, 0.42)),
        ):
            page = doc.new_page(width=360, height=450)
            page.draw_rect(fitz.Rect(0, 0, 360, 140), fill=color, color=None)
            page.insert_text((30, 62), f'PAGE {number}', fontsize=17, color=(1, 1, 1))
            page.insert_text((30, 107), label, fontsize=33, color=(1, 1, 1))
            page.insert_text((30, 185), 'EasyPDF organizer sample', fontsize=17)
            page.insert_text((30, 218), 'Synthetic content for the demo.', fontsize=13)
        payload = doc.tobytes()
    return send_file(BytesIO(payload), mimetype='application/pdf', download_name='EasyPDF-sample.pdf')


@app.route('/organize-upload', methods=['POST'])
@limit_required
def organize_upload():
    try:
        with open_organizer_pdf() as doc:
            pages = []
            for page in doc:
                rect = page.rect
                scale = min(160 / max(rect.width, 1), 200 / max(rect.height, 1))
                pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False)
                pages.append(base64.b64encode(pix.tobytes('png')).decode('ascii'))
        return jsonify({'pages': pages})
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    except RuntimeError:
        logger.exception('Could not render organizer thumbnails')
        return jsonify({'error': 'Could not render this PDF.'}), 422


@app.route('/organize-save', methods=['POST'])
@limit_required
def organize_save():
    try:
        order = request.form.getlist('order', type=int)
        if not order or len(order) != len(request.form.getlist('order')):
            return jsonify({'error': 'Select at least one page to keep.'}), 400
        with open_organizer_pdf() as doc, fitz.open() as output:
            if len(order) > len(doc) or len(set(order)) != len(order) or any(
                i < 0 or i >= len(doc) for i in order
            ):
                return jsonify({'error': 'Invalid page order.'}), 400
            for index in order:
                output.insert_pdf(doc, from_page=index, to_page=index)
            payload = output.tobytes(garbage=3, deflate=True)
        response = send_file(
            BytesIO(payload), mimetype='application/pdf',
            as_attachment=True, download_name='EasyPDF-organized.pdf',
        )
        response.headers['Cache-Control'] = 'no-store'
        return response
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    except RuntimeError:
        logger.exception('Could not export organized PDF')
        return jsonify({'error': 'Could not export this PDF.'}), 422


# ---------------------------------------------------------------------------
# Download & Health
# ---------------------------------------------------------------------------

@app.route('/download/<filename>')
def download_file(filename):
    file_path = os.path.join(app.config['DOWNLOAD_FOLDER'], filename)
    if not os.path.exists(file_path):
        abort(404)

    # Use the original filename if provided via query param
    custom_name = request.args.get('name')
    if custom_name:
        download_name = custom_name
    else:
        ext = os.path.splitext(filename)[1]
        friendly_names = {
            '.pdf': 'EasyPDF_converted.pdf',
            '.docx': 'EasyPDF_converted.docx',
            '.zip': 'EasyPDF_images.zip',
            '.png': 'EasyPDF_image.png',
        }
        download_name = friendly_names.get(ext, f'EasyPDF_file{ext}')

    response = send_file(file_path, as_attachment=True, download_name=download_name)

    # Schedule cleanup after sending
    @response.call_on_close
    def _cleanup():
        cleanup_file(file_path)

    return response


@app.route('/health')
def health():
    """Health check endpoint for Render or monitoring."""
    return jsonify({'status': 'ok'}), 200


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    app.run(host='127.0.0.1', port=int(os.environ.get('PORT', 8080)))
