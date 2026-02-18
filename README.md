# EasyPDF - Premium PDF Converter

A robust, local web application for converting, editing, and managing PDF documents. Now featuring a modern glassmorphism UI, dark mode support, and advanced page organization tools.

## 🚀 Features

### New in v7 (Final) 🌟
- **Organize Pages**: Visual drag-and-drop interface to reorder, delete, or rearrange PDF pages.
- **Markdown to PDF**: Convert `.md` files to professionally formatted PDFs.
- **Keynote to PPT**: Convert Apple Keynote `.key` presentations to PowerPoint `.pptx`.
- **Dark Mode**: Fully supported dark theme with persistent preference saving.
- **UI Overhaul**: Premium glassmorphism design, horizontal processing grids, and smooth animations.

### Core Features
- **Word to PDF**: Convert `.docx` files to `.pdf` with high fidelity.
- **PDF to Word**: Convert `.pdf` files back to editable `.docx` documents.
- **Merge PDFs**: Combine multiple PDF documents into a single file with reordering support.
- **Split PDF**: Extract specific pages or ranges (e.g., 1, 3-5) from a PDF.
- **Image to PDF**: Convert JPG, JPEG, and PNG images to PDF.
- **PDF to Image**: Extract high-quality PNG images from PDF pages.
- **PDF Compression**: Reduce PDF file size efficiently.
- **PDF Protection**: Secure documents with password encryption.
- **PDF Rotation**: Rotate pages 90, 180, or 270 degrees.
- **Watermark PDF**: Add custom text overlays to documents.

## 🛠️ Installation & Usage

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/SathvikBhaskar/PDF-converter.git
    cd PDF-converter
    ```

2.  **Install Dependencies**:
    Requires Python 3.x installed.
    ```bash
    pip install flask docx2pdf pdf2docx PyMuPDF pypdf pillow markdown xhtml2pdf aspose-slides
    ```
    *Note: `docx2pdf` requires Microsoft Word to be installed on Windows.*

3.  **Run the Application**:
    ```bash
    python app.py
    ```

4.  **Open in Browser**:
    Navigate to `http://127.0.0.1:5000`

## 🆚 Version History

| Feature | v1 | v2-v4 | v5-v6 | v7 (Final) |
|---------|----|-------|-------|--------------|
| **Format Conversion** | Word→PDF | +PDF→Word, Image→PDF | +PDF→Image | +Markdown→PDF, Keynote→PPT |
| **PDF Tools** | - | Merge | Split, Compress, Protect, Rotate, Watermark | **+Organize Pages** |
| **UI Design** | Basic | Multi-page | Functional | **Premium Glassmorphism** |
| **Theme** | Light | Light | Light | **Light & Dark Mode** |

## 📜 License
This project is open source.
