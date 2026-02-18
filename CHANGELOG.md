# Changelog

## [v6.1.0] - 2026-02-18

### Added
- **PDF Watermarking**: New tool to add custom text watermarks to all pages of a PDF.
- **Route**: Added `/watermark-pdf` page and `/watermark` endpoint.
- **UI**: Added Watermark to the unified navigation bar.

## [v6.0.0] - 2026-02-18

### Added
- **PDF to Image**: Extract high-quality PNG images from PDF pages (using PyMuPDF).
- **PDF Compression**: Built-in tool to reduce PDF file size.
- **PDF Protection**: Secured documents with premium password encryption.
- **PDF Rotation**: Integrated multi-angle rotation (90°, 180°, 270°) for pages.
- **Unified Premium UI**: Refined navigation system with consistent glassmorphism across all pages.

## [v5.0.0] - 2026-02-18

### Added
- **Split PDF**: New tool to extract specific pages or page ranges from a PDF.
- **Range Input**: Added a dynamic range input field to specify pages.
- **Improved Navigation**: Added Split PDF to the navigation bar across all tools.

## [v4.0.0] - 2026-02-18

### Added
- **Image to PDF**: New tool to convert images (`.jpg`, `.png`, `.jpeg`) into a single PDF.
- **Image Support**: Logic to handle image file types in upload and validation.
- **Combined Interface**: Reused the flexible file list and reordering UI for images.

## [v3.0.0] - 2026-02-18

### Added
- **Merge PDFs**: New tool to combine multiple PDF files into one.
- **Multiple File Upload**: Support for selecting and uploading multiple files for merging.
- **PDF Reordering**: Ability to move files up and down in the list before merging.
- **Dynamic File List**: Visual list of selected files with remove and reorder options.

### Changed
- **UI Improvements**: Enhanced dropzone to remain visible for adding more files.
- **Navigation**: Added "Merge PDFs" to the navigation bar.

## [v2.0.0] - 2026-02-18

### Added
- **PDF to Word Conversion**: New feature to convert `.pdf` files to editable `.docx` Word documents.
- **Dual Mode Support**: Separate pages for "Word to PDF" and "PDF to Word".
- **Navigation Bar**: New navigation bar to easily switch between conversion tools.
- **Backend Routes**: Added `/pdf-to-word` route (page) and `/convert-to-word` endpoint (API).
- **Frontend Templates**: Added `pdf_to_word.html` template.

### Changed
- **UI/UX**: Updated `index.html` to include the navigation bar.
- **Styles**: Added glassmorphism styles for the navigation bar in `style.css`.
- **Script Logic**: Refactored `script.js` to handle file validation and API calls for both conversion modes dynamically.
