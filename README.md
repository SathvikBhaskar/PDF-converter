# Word to PDF & PDF to Word Converter (v2)

A premium, local web application for converting documents between Word and PDF formats.

## 🚀 Features

### Core Features (v1)
- **Word to PDF**: Convert `.docx` files to `.pdf` with high fidelity using `docx2pdf`.
- **Drag & Drop**: Intuitive file upload zone.
- **Local Processing**: Secure conversion on your own machine.
- **Premium UI**: Modern glassmorphism design with smooth animations.

### New in v3 🌟
- **Merge PDFs**: Combine multiple PDF documents into a single file.
- **File Reordering**: Rearrange the order of files before merging.
- **Batch Upload**: Add multiple files at once and continue adding more.

### New in v2
- **PDF to Word**: Convert `.pdf` files back to editable `.docx` Word documents.
- **Dual Mode Interface**: Dedicated pages for each conversion type.
- **Navigation Bar**: Seamlessly switch between tools at the top of the page.
- **Smart Validation**: Automatically validates file types based on the selected tool.

## 🆚 Version Comparison

| Feature | Main (v1) | v2 | v3 (Current) |
|---------|-----------|----|--------------|
| **Word to PDF** | ✅ Yes | ✅ Yes | ✅ Yes |
| **PDF to Word** | ❌ No | ✅ Yes | ✅ Yes |
| **Merge PDFs** | ❌ No | ❌ No | ✅ Yes |
| **Reorder Files** | ❌ N/A | ❌ N/A | ✅ Yes |
| **Interface** | Single Page | Multi-page | Multi-page |
| **Routes** | `/`, `/convert` | `/`, `/pdf-to-word`, `/convert-*` |

## 🛠️ Installation & Usage

1.  **Clone the repository**:
    ```bash
    git clone -b v3 https://github.com/SathvikBhaskar/PDF-converter.git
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
