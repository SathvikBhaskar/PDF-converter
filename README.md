# EasyPDF - Premium PDF Converter

A robust, local and cloud-ready web application for converting, editing, and managing PDF documents. Now featuring a modern glassmorphism UI, dark mode support, and advanced page organization tools.

## 🚀 Features

### Latest Updates 🌟
- **PPT to PDF**: Convert `.ppt` and `.pptx` presentations to PDF with high-fidelity formatting (LibreOffice powered).
- **Organize Pages**: Visual drag-and-drop interface to reorder, delete, or rearrange PDF pages.
- **Markdown to PDF**: Convert `.md` files to professionally formatted PDFs.
- **Dark Mode**: Fully supported dark theme with persistent preference saving.
- **UI Overhaul**: Premium glassmorphism design, horizontal processing grids, and smooth animations.

### Core Features
- **Word to PDF**: Convert `.docx` files to `.pdf`.
- **PDF to Word**: Convert `.pdf` files back to editable `.docx` documents.
- **Merge PDFs**: Combine multiple PDF documents into a single file.
- **Split PDF**: Extract specific pages or ranges from a PDF.
- **Image to PDF**: Convert JPG, JPEG, and PNG images to PDF.
- **PDF to Image**: Extract high-quality PNG images from PDF pages.
- **PDF Protection**: Secure documents with password encryption.
- **Unlock PDF**: Remove password protection from encrypted PDF files.
- **Watermark PDF**: Add custom text overlays to documents.

## 🛠️ Installation & Usage

### 1. Clone the repository
```bash
git clone https://github.com/SathvikBhaskar/PDF-converter.git
cd PDF-converter
```

### 2. Install Dependencies
Ensure you have Python 3.11+ installed. Use the following command to install required modules:
```bash
python -m pip install flask docx2pdf pdf2docx PyMuPDF pypdf pillow markdown xhtml2pdf Authlib requests python-dotenv
```

### 3. System Requirements (LibreOffice)
For **Word/PPT to PDF** conversion on Linux (Render) and for reliable local conversion, **LibreOffice** is required:
- **Windows**: Install [LibreOffice](https://www.libreoffice.org/download/download/) to enable background conversion.
- **Linux/Docker**: Handled automatically by the `Dockerfile` (includes `libreoffice-writer` and `libreoffice-impress`).

### 4. Run the Application
```bash
python app.py
```

### 5. Open in Browser
Navigate to `http://localhost:8080` (Default Port: 8080)

## 🆚 Version History

| Feature | v1-v6 | v7 | v8 (Current) |
|---------|-------|----|--------------|
| **Formate** | Word/Image/PDF | +MD to PDF | **+PPT to PDF** |
| **Tools** | Basic Split/Merge | +Organize Pages | **+Stability Fixes** |
| **Design** | Basic | Premium Glass | **+Custom SVG Branding** |
| **Port** | 5000 | 5000 | **8080 (Prod Ready)** |

---
**Developed by [Voduri Sathvik Bhaskar](https://github.com/SathvikBhaskar)**  
[Email](mailto:sathvikbhaskar2005@gmail.com) | [LinkedIn](https://www.linkedin.com/in/sathvik-bhaskar-36573631a/) | [GitHub](https://github.com/SathvikBhaskar)
