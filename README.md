# Word to PDF & PDF to Word Converter (v2)

A premium, local web application for converting documents between Word and PDF formats.

## 🚀 Features

### Core Features (v1)
- **Word to PDF**: Convert `.docx` files to `.pdf` with high fidelity using `docx2pdf`.
- **Drag & Drop**: Intuitive file upload zone.
- **Local Processing**: Secure conversion on your own machine.
- **Premium UI**: Modern glassmorphism design with smooth animations.

### New in v6 🌟
- **PDF to Image**: Extract high-quality PNG images from PDF pages.
- **PDF Compression**: Reduce PDF file size with one click.
- **PDF Protection**: Secure your documents with password encryption.
- **PDF Rotation**: Fix or change page orientation (90, 180, 270 degrees).

### New in v5 🌟
- **Split PDF**: Extract specific pages or ranges from a PDF document.
- **Range Support**: Flexible input for individual pages and page ranges (e.g., 1, 3-5).

### New in v4 🌟
- **Image to PDF**: Convert photos and images into professional PDF documents.
- **Multi-format Support**: Works with JPG, JPEG, and PNG files.

### New in v3
- **Merge PDFs**: Combine multiple PDF documents into a single file.
- **File Reordering**: Rearrange the order of files before merging.
- **Batch Upload**: Add multiple files at once and continue adding more.

### New in v2
- **PDF to Word**: Convert `.pdf` files back to editable `.docx` Word documents.
- **Dual Mode Interface**: Dedicated pages for each conversion type.
- **Navigation Bar**: Seamlessly switch between tools at the top of the page.
- **Smart Validation**: Automatically validates file types based on the selected tool.

## 🆚 Version Comparison

| Feature | Main (v1) | v2 | v3 | v4 | v5 (Current) |
|---------|-----------|----|----|----|--------------|
| **Word to PDF** | ✅ Yes | ✅ Yes | ✅ Yes | ✅ Yes | ✅ Yes |
| **PDF to Word** | ❌ No | ✅ Yes | ✅ Yes | ✅ Yes | ✅ Yes |
| **Merge PDFs** | ❌ No | ❌ No | ✅ Yes | ✅ Yes | ✅ Yes |
| **Image to PDF** | ❌ No | ❌ No | ❌ No | ✅ Yes | ✅ Yes |
| **PDF to Image** | ❌ No | ❌ No | ❌ No | ❌ No | ❌ No | ✅ Yes |
| **Compress PDF** | ❌ No | ❌ No | ❌ No | ❌ No | ❌ No | ✅ Yes |
| **Protect PDF** | ❌ No | ❌ No | ❌ No | ❌ No | ❌ No | ✅ Yes |
| **Rotate PDF** | ❌ No | ❌ No | ❌ No | ❌ No | ❌ No | ✅ Yes |
| **Interface** | Single Page | Multi-page | Multi-page | Multi-page | Multi-page | Premium |
| **Routes** | `/`, `/convert` | `/`, `/pdf-to-word`, `/convert-*` | ... | ... | ... | Full Suite |

## 🛠️ Installation & Usage

1.  **Clone the repository**:
    ```bash
    git clone -b v4 https://github.com/SathvikBhaskar/PDF-converter.git
    cd PDF-converter
    ```

2.  **Install Dependencies**:
    Requires Python installed.
    ```bash
    pip install flask docx2pdf pdf2docx
    ```
    *Note: `docx2pdf` requires Microsoft Word to be installed on Windows.*

3.  **Run the Application**:
    ```bash
    python app.py
    ```

4.  **Open in Browser**:
    Navigate to `http://127.0.0.1:5000`

## 📜 Changelog
See [CHANGELOG.md](CHANGELOG.md) for detailed release notes.
