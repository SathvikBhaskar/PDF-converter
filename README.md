# EasyPDF

A Flask web app for organizing and converting PDF files. Preview a document page by page, drag pages into a new order, remove what you don't need, and download the result.

## Try it online

[Open the live PDF organizer](https://easypdf-app.onrender.com/organize-pdf) and click **Try sample PDF**. The app loads three sample pages, so you don’t need to upload a file or sign in. Drag page 3 before page 1, remove page 2, then click **Download organized PDF**. The output should contain pages 3 and 1, in that order.

[Browse all EasyPDF tools](https://easypdf-app.onrender.com/)

![EasyPDF organizer: preview the sample, move page 3, remove page 2, and download](docs/organizer-demo.gif)

## Run locally

The Docker image includes LibreOffice for Word and PowerPoint conversion.

```sh
git clone https://github.com/SathvikBhaskar/PDF-converter.git
cd PDF-converter
docker build -t easypdf .
docker run --rm -p 127.0.0.1:8080:8080 easypdf
```

Once the container is running, paste `http://127.0.0.1:8080/organize-pdf` into your browser. That address works only on the machine running EasyPDF. For the hosted version, use the live link above.

<details>
<summary>Run without Docker</summary>

```sh
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Use Python 3.12 to match the verification environment. Install LibreOffice separately for Office conversion on Linux; the organizer does not need it. The development server listens on loopback by default.

</details>

## What it does

| Workflow | Stack |
| --- | --- |
| Preview, reorder and remove PDF pages | PyMuPDF, Flask, vanilla JavaScript |
| Merge, split, rotate, compress, watermark and handle password-protected PDFs | pypdf and PyMuPDF |
| Convert Word, PowerPoint, images and Markdown to PDF | LibreOffice, Pillow and xhtml2pdf |
| Convert PDF to Word | pdf2docx |

The organizer takes a PDF in each of its two requests: first to render bounded thumbnails, then to export the original pages in the requested order. This avoids keeping a staged upload on disk between requests. Other tools can write to temporary folders. The app caps the request body at 16 MiB; the organizer accepts unencrypted PDFs with up to 50 pages. Guest requests count toward a daily limit, including both organizer steps.

## Verification

```sh
python -m unittest -v
```

The tests use synthetic documents and a temporary SQLite database. They cover app startup routes, image previews, the contents and ordering of the exported PDF, invalid input, page count, and the guest limit. A Chromium smoke check against Gunicorn verified drag-and-drop, keyboard controls and the downloaded page order. Synthetic DOCX and PPTX conversions passed with LibreOffice. The container recipe was reviewed; the image itself was not built in the verification environment.

**Demo scope:** Use the built-in sample or synthetic documents on the hosted demo. The live organizer page and sample were checked on Render; the export workflow was verified locally. Google sign-in and multi-user file isolation were not verified.

[MIT license](LICENSE)
