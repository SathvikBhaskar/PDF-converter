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

    let currentFiles = [];

    // --- Drag and Drop Events ---
    if (dropZone) {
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
    }

    if (fileInput) {
        fileInput.addEventListener('change', function () {
            handleFiles(this.files);
        });
    }

    function handleFiles(files) {
        if (!convertBtn) return; // Guard clause

        const type = convertBtn.dataset.type;
        const isMerge = type === 'merge-pdfs';
        const isImageToPdf = type === 'image-to-pdf';

        if (isMerge || isImageToPdf) {
            // Append files for merge or image-to-pdf
            currentFiles = currentFiles || [];
            for (let i = 0; i < files.length; i++) {
                if (validateFile(files[i])) {
                    currentFiles.push(files[i]);
                }
            }
        } else {
            // Single file for others
            if (files.length > 0) {
                if (validateFile(files[0])) {
                    currentFiles = [files[0]];
                }
            }
        }

        if (currentFiles.length > 0) {
            updateUIState(true);
        }
    }

    function validateFile(file) {
        if (!convertBtn) return false;

        const type = convertBtn.dataset.type;
        const isPdfSource = ['pdf-to-word', 'merge-pdfs', 'split-pdf', 'pdf-to-images', 'compress-pdf', 'protect-pdf', 'unlock-pdf', 'rotate-pdf', 'watermark-pdf', 'organize-pdf'].includes(type);
        const isImageSource = type === 'image-to-pdf';
        const isMdSource = type === 'md-to-pdf';

        let expectedExts = ['.docx'];
        if (isPdfSource) {
            expectedExts = ['.pdf'];
        } else if (isImageSource) {
            expectedExts = ['.jpg', '.jpeg', '.png'];
        } else if (isMdSource) {
            expectedExts = ['.md'];
        } else if (type === 'ppt-to-pdf') {
            expectedExts = ['.ppt', '.pptx'];
        }

        const fileName = file.name.toLowerCase();
        const isValid = expectedExts.some(ext => fileName.endsWith(ext));

        if (!isValid) {
            showError(`Please upload a valid ${expectedExts.join(', ')} file.`);
            return false;
        }
        showError('');
        return true;
    }

    function showError(msg) {
        if (errorMessage) {
            errorMessage.textContent = msg;
            errorMessage.style.display = msg ? 'block' : 'none';
        }
    }

    function updateUIState(hasFile) {
        if (!convertBtn) return;

        const type = convertBtn.dataset.type;
        const isMerge = type === 'merge-pdfs';
        const isImageToPdf = type === 'image-to-pdf';
        const isSplit = type === 'split-pdf';
        const isProtect = type === 'protect-pdf';
        const isUnlock = type === 'unlock-pdf';
        const isCompress = type === 'compress-pdf';
        const isRotate = type === 'rotate-pdf';
        const isWatermark = type === 'watermark-pdf';

        const fileList = document.getElementById('file-list');
        const splitOptions = document.getElementById('split-options');
        const protectOptions = document.getElementById('protect-options');
        const unlockOptions = document.getElementById('unlock-options');
        const compressOptions = document.getElementById('compress-options');
        const rotateOptions = document.getElementById('rotate-options');
        const watermarkOptions = document.getElementById('watermark-options');

        if (hasFile) {
            if (isMerge || isImageToPdf) {
                if (dropZone) {
                    dropZone.style.display = 'block';
                    dropZone.querySelector('h3').textContent = 'Add more files';
                }

                if (fileList) {
                    fileList.style.display = 'block';
                    fileList.innerHTML = '';
                    currentFiles.forEach((file, index) => {
                        const item = document.createElement('div');
                        item.className = 'file-item';

                        let iconClass = 'fa-file-pdf';
                        if (isImageToPdf) iconClass = 'fa-file-image';

                        item.innerHTML = `
                            <span><i class="fas ${iconClass}"></i> ${file.name}</span>
                            <div class="file-actions">
                                ${index > 0 ? `<i class="fas fa-arrow-up" onclick="moveFile(${index}, -1)" title="Move Up"></i>` : ''}
                                ${index < currentFiles.length - 1 ? `<i class="fas fa-arrow-down" onclick="moveFile(${index}, 1)" title="Move Down"></i>` : ''}
                                <i class="fas fa-times" onclick="removeFile(${index})" title="Remove"></i>
                            </div>
                        `;
                        fileList.appendChild(item);
                    });
                }
                convertBtn.disabled = false;

                window.removeFile = function (index) {
                    currentFiles.splice(index, 1);
                    updateUIState(currentFiles.length > 0);
                };

                window.moveFile = function (index, direction) {
                    const newIndex = index + direction;
                    if (newIndex >= 0 && newIndex < currentFiles.length) {
                        const temp = currentFiles[index];
                        currentFiles[index] = currentFiles[newIndex];
                        currentFiles[newIndex] = temp;
                        updateUIState(true);
                    }
                };
            } else {
                if (dropZone) dropZone.style.display = 'none';
                if (fileInfo) {
                    fileInfo.style.display = 'flex';
                    fileName.textContent = currentFiles[0].name;
                }

                if (isSplit && splitOptions) splitOptions.style.display = 'block';
                if (isProtect && protectOptions) protectOptions.style.display = 'block';
                if (isUnlock && unlockOptions) unlockOptions.style.display = 'block';
                if (isCompress && compressOptions) compressOptions.style.display = 'block';
                if (isRotate && rotateOptions) rotateOptions.style.display = 'block';
                if (isWatermark && watermarkOptions) watermarkOptions.style.display = 'block';

                convertBtn.disabled = false;
            }
        } else {
            if (dropZone) {
                dropZone.style.display = 'block';
                let msg = 'Drag & Drop your file here';
                if (isMerge) msg = 'Drag & Drop your PDF files here';
                if (isImageToPdf) msg = 'Drag & Drop your Image files here';
                const h3 = dropZone.querySelector('h3');
                if (h3) h3.textContent = msg;
            }

            if (fileList) fileList.style.display = 'none';
            if (fileInfo) fileInfo.style.display = 'none';
            if (splitOptions) splitOptions.style.display = 'none';
            if (protectOptions) protectOptions.style.display = 'none';
            if (unlockOptions) unlockOptions.style.display = 'none';
            if (compressOptions) compressOptions.style.display = 'none';
            if (rotateOptions) rotateOptions.style.display = 'none';
            if (watermarkOptions) watermarkOptions.style.display = 'none';

            const compressStats = document.getElementById('compress-stats');
            if (compressStats) compressStats.style.display = 'none';

            convertBtn.disabled = true;
            if (resultArea) resultArea.style.display = 'none';
            if (fileInput) fileInput.value = '';

            if (document.getElementById('page-ranges')) document.getElementById('page-ranges').value = '';
            if (document.getElementById('password')) document.getElementById('password').value = '';
            if (document.getElementById('watermark-text')) document.getElementById('watermark-text').value = '';
        }
    }

    if (removeFileBtn) {
        removeFileBtn.addEventListener('click', () => {
            currentFiles = [];
            updateUIState(false);
        });
    }

    if (convertBtn) {
        convertBtn.addEventListener('click', async () => {
            if (!currentFiles || currentFiles.length === 0) return;

            setLoading(true);
            const formData = new FormData();
            const type = convertBtn.dataset.type;
            let endpoint = '/convert';

            if (type === 'pdf-to-word') endpoint = '/convert-to-word';
            if (type === 'ppt-to-pdf') endpoint = '/convert-ppt';
            if (type === 'merge-pdfs') endpoint = '/merge';
            if (type === 'image-to-pdf') endpoint = '/images-to-pdf';
            if (type === 'pdf-to-images') endpoint = '/pdf-to-images';
            if (type === 'compress-pdf') {
                endpoint = '/compress';
                const qualityEl = document.getElementById('compress-quality');
                if (qualityEl) formData.append('quality', qualityEl.value);
            }
            if (type === 'protect-pdf') {
                endpoint = '/protect';
                formData.append('password', document.getElementById('password').value);
            }
            if (type === 'unlock-pdf') {
                endpoint = '/unlock';
                formData.append('password', document.getElementById('password').value);
            }
            if (type === 'rotate-pdf') {
                endpoint = '/rotate';
                formData.append('angle', document.getElementById('rotate-angle').value);
            }
            if (type === 'split-pdf') {
                endpoint = '/split';
                formData.append('ranges', document.getElementById('page-ranges').value);
            }
            if (type === 'watermark-pdf') {
                endpoint = '/watermark';
                formData.append('text', document.getElementById('watermark-text').value);
            }
            if (type === 'md-to-pdf') endpoint = '/convert-md';


            if (['merge-pdfs', 'image-to-pdf'].includes(type)) {
                currentFiles.forEach(file => {
                    formData.append('files', file);
                });
            } else {
                formData.append('file', currentFiles[0]);
            }

            try {
                const response = await fetch(endpoint, {
                    method: 'POST',
                    body: formData
                });

                const data = await response.json();

                if (response.ok) {
                    // Build download name from original filename
                    let downloadName = '';
                    const origName = currentFiles.length > 0 ? currentFiles[0].name : '';
                    const baseName = origName.replace(/\.[^/.]+$/, '');

                    const nameMap = {
                        'word-to-pdf': baseName + '.pdf',
                        'ppt-to-pdf': baseName + '.pdf',
                        'pdf-to-word': baseName + '.docx',
                        'md-to-pdf': baseName + '.pdf',
                        'compress-pdf': origName,
                        'protect-pdf': origName,
                        'unlock-pdf': origName,
                        'rotate-pdf': origName,
                        'watermark-pdf': origName,
                        'split-pdf': baseName + '_split.pdf',
                        'merge-pdfs': 'merged.pdf',
                        'image-to-pdf': 'images.pdf',
                        'pdf-to-images': baseName + '_images.zip',
                        'organize-pdf': origName,
                    };
                    downloadName = nameMap[type] || origName || '';

                    showSuccess(data.download_url, downloadName);

                    // Show compression stats if available
                    if (data.original_size && data.compressed_size) {
                        showCompressStats(data.original_size, data.compressed_size, data.reduction);
                    }
                } else {
                    showError(data.error || 'Operation failed. Please try again.');
                }
            } catch (error) {
                showError('Network error. Please try again.');
                console.error('Error:', error);
            } finally {
                setLoading(false);
            }
        });
    }

    function setLoading(isLoading) {
        if (!convertBtn) return;

        const type = convertBtn.dataset.type;
        const labels = {
            'word-to-pdf': 'Convert to PDF',
            'pdf-to-word': 'Convert to Word',
            'image-to-pdf': 'Convert to PDF',
            'merge-pdfs': 'Merge PDFs',
            'split-pdf': 'Split PDF',
            'pdf-to-images': 'Extract Images',
            'compress-pdf': 'Compress PDF',
            'protect-pdf': 'Protect PDF',
            'unlock-pdf': 'Unlock PDF',
            'rotate-pdf': 'Rotate PDF',
            'watermark-pdf': 'Add Watermark',
            'md-to-pdf': 'Convert to PDF'
        };

        const activeLabels = {
            'word-to-pdf': 'Converting...',
            'pdf-to-word': 'Converting...',
            'image-to-pdf': 'Converting...',
            'merge-pdfs': 'Merging...',
            'split-pdf': 'Splitting...',
            'pdf-to-images': 'Extracting...',
            'compress-pdf': 'Compressing...',
            'protect-pdf': 'Protecting...',
            'unlock-pdf': 'Unlocking...',
            'rotate-pdf': 'Rotating...',
            'watermark-pdf': 'Adding Watermark...',
            'md-to-pdf': 'Converting...'
        };

        const buttonText = labels[type] || 'Process';

        if (isLoading) {
            convertBtn.classList.add('loading');
            convertBtn.disabled = true;
            convertBtn.querySelector('span').textContent = activeLabels[type] || 'Processing...';
        } else {
            convertBtn.classList.remove('loading');
            convertBtn.querySelector('span').textContent = buttonText;
            convertBtn.disabled = false;
        }
    }

    function showSuccess(url, downloadName) {
        if (resultArea && downloadLink) {
            resultArea.style.display = 'block';
            if (downloadName) {
                downloadLink.href = url + '?name=' + encodeURIComponent(downloadName);
                downloadLink.setAttribute('download', downloadName);
            } else {
                downloadLink.href = url;
            }
        }
    }

    function showCompressStats(originalSize, compressedSize, reduction) {
        const statsEl = document.getElementById('compress-stats');
        if (!statsEl) return;

        function formatSize(bytes) {
            if (bytes < 1024) return bytes + ' B';
            if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
            return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
        }

        let reductionHtml;
        if (reduction <= 0) {
            reductionHtml = `<div class="stats-row" style="color:var(--text-muted);margin-top:6px;padding-top:8px;border-top:1px solid var(--border-color);">
                <span>This PDF is already well-optimized. Try <strong>High</strong> or <strong>Maximum</strong> for more compression.</span>
            </div>`;
        } else {
            reductionHtml = `<div class="stats-row highlight"><span>Reduced by:</span> <strong>${reduction}%</strong></div>`;
        }

        statsEl.innerHTML = `
            <div class="stats-row"><span>Original:</span> <strong>${formatSize(originalSize)}</strong></div>
            <div class="stats-row"><span>Compressed:</span> <strong>${formatSize(compressedSize)}</strong></div>
            ${reductionHtml}
        `;
        statsEl.style.display = 'block';
    }

    // --- Theme Toggle Logic ---
    const themeToggle = document.getElementById('theme-toggle');
    const htmlElement = document.documentElement;

    // Initial check (run immediately)
    const savedTheme = localStorage.getItem('theme') || 'light';
    htmlElement.setAttribute('data-theme', savedTheme);
    if (themeToggle) updateThemeIcon(savedTheme);

    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            const currentTheme = htmlElement.getAttribute('data-theme');
            const newTheme = currentTheme === 'light' ? 'dark' : 'light';

            htmlElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeIcon(newTheme);
        });
    }

    function updateThemeIcon(theme) {
        if (!themeToggle) return;
        const icon = themeToggle.querySelector('i');
        if (icon) {
            if (theme === 'dark') {
                icon.classList.remove('fa-moon');
                icon.classList.add('fa-sun');
            } else {
                icon.classList.remove('fa-sun');
                icon.classList.add('fa-moon');
            }
        }
    }
});
