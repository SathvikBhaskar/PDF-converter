document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const fileInfo = document.getElementById('file-info');
    const fileName = document.getElementById('file-name');
    const removeFileBtn = document.getElementById('remove-file');
    const convertBtn = document.getElementById('convert-btn');
    const resultArea = document.getElementById('result-area');
    const downloadLink = document.getElementById('download-link');
    const errorMessage = document.getElementById('error-message');

    let currentFile = null;

    // Drag and Drop Events
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, highlight, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, unhighlight, false);
    });

    function highlight(e) {
        dropZone.classList.add('dragover');
    }

    function unhighlight(e) {
        dropZone.classList.remove('dragover');
    }

    dropZone.addEventListener('drop', handleDrop, false);

    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;
        handleFiles(files);
    }

    fileInput.addEventListener('change', function () {
        handleFiles(this.files);
    });

    function handleFiles(files) {
        if (files.length > 0) {
            const file = files[0];
            if (validateFile(file)) {
                currentFile = file;
                updateUIState(true);
            }
        }
    }

    function validateFile(file) {
        if (!file.name.endsWith('.docx')) {
            showError('Please upload a valid .docx file.');
            return false;
        }
        showError(''); // Clear error
        return true;
    }

    function showError(msg) {
        errorMessage.textContent = msg;
        errorMessage.style.display = msg ? 'block' : 'none';
    }

    function updateUIState(hasFile) {
        if (hasFile) {
            dropZone.style.display = 'none';
            fileInfo.style.display = 'flex';
            fileName.textContent = currentFile.name;
            convertBtn.disabled = false;
        } else {
            dropZone.style.display = 'block';
            fileInfo.style.display = 'none';
            convertBtn.disabled = true;
            resultArea.style.display = 'none';
            fileInput.value = ''; // Reset input
            currentFile = null;
        }
    }

    removeFileBtn.addEventListener('click', () => {
        updateUIState(false);
    });

    convertBtn.addEventListener('click', async () => {
        if (!currentFile) return;

        setLoading(true);
        const formData = new FormData();
        formData.append('file', currentFile);

        try {
            const response = await fetch('/convert', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (response.ok) {
                showSuccess(data.download_url);
            } else {
                showError(data.error || 'Conversion failed. Please try again.');
            }
        } catch (error) {
            showError('Network error. Please try again.');
            console.error('Error:', error);
        } finally {
            setLoading(false);
        }
    });

    function setLoading(isLoading) {
        if (isLoading) {
            convertBtn.classList.add('loading');
            convertBtn.disabled = true;
            convertBtn.querySelector('span').textContent = 'Converting...';
        } else {
            convertBtn.classList.remove('loading');
            convertBtn.querySelector('span').textContent = 'Convert to PDF';
            // We keep it disabled if success to force reset or we can re-enable to convert again.
            // Let's re-enable if they want to retry or just change file
            convertBtn.disabled = false;
        }
    }

    function showSuccess(url) {
        resultArea.style.display = 'block';
        downloadLink.href = url;
    }
});
