(() => {
    const root = document.getElementById('organizer');
    const get = id => document.getElementById(id);
    const dropZone = get('organizer-drop-zone');
    const input = get('organizer-input');
    const choose = get('select-file');
    const sample = get('sample-file');
    const grid = get('page-grid');
    const save = get('save-order-btn');
    const status = get('organizer-status');
    const error = get('organizer-error');
    let file = null;
    let pages = [];
    let busy = false;
    let dragged = null;

    function setBusy(value) {
        busy = value;
        choose.disabled = sample.disabled = save.disabled = value;
        grid.inert = value;
    }

    async function checked(response) {
        if (response.ok) return response;
        const body = await response.json().catch(() => ({}));
        const fallback = response.status === 413 ? 'The PDF is too large.' : 'The request failed. Try again.';
        throw new Error(body.error || fallback);
    }

    function move(from, to, focusControl) {
        if (busy || from === to || to < 0 || to >= pages.length) return;
        const [page] = pages.splice(from, 1);
        pages.splice(to, 0, page);
        render();
        const card = grid.children[to];
        if (focusControl) {
            const button = card.querySelector(`[data-action="${focusControl}"]`);
            (button.disabled ? card.querySelector('button:not(:disabled)') : button)?.focus();
        }
        status.textContent = `Page ${page.index + 1} moved to position ${to + 1}.`;
    }

    function render() {
        grid.replaceChildren();
        pages.forEach((page, position) => {
            const card = document.createElement('li');
            card.className = 'page-item';
            card.draggable = true;

            const original = page.index + 1;
            const image = new Image();
            image.src = `data:image/png;base64,${page.preview}`;
            image.alt = `Preview of page ${original}`;
            image.draggable = false;
            const label = document.createElement('span');
            label.textContent = `Page ${original}`;
            card.append(image, label);

            const controls = document.createElement('div');
            controls.className = 'organizer-actions';
            for (const [name, icon, label, disabled, action] of [
                ['earlier', '←', 'Move earlier', position === 0, () => move(position, position - 1, 'earlier')],
                ['later', '→', 'Move later', position === pages.length - 1, () => move(position, position + 1, 'later')],
                ['remove', '×', 'Remove', pages.length === 1, () => {
                    pages.splice(position, 1);
                    render();
                    const next = grid.children[Math.min(position, pages.length - 1)];
                    (next.querySelector('button:not(:disabled)') || save).focus();
                    status.textContent = `Page ${original} removed. ${pages.length} remaining.`;
                }],
            ]) {
                const button = document.createElement('button');
                button.type = 'button';
                button.dataset.action = name;
                button.textContent = icon;
                button.title = `${label}: page ${original}`;
                button.setAttribute('aria-label', button.title);
                button.disabled = disabled;
                button.addEventListener('click', action);
                controls.append(button);
            }
            card.append(controls);

            card.addEventListener('dragstart', event => {
                if (busy || event.target.closest('button')) {
                    event.preventDefault();
                    return;
                }
                dragged = position;
                event.dataTransfer.setData('text/plain', String(original));
                event.dataTransfer.effectAllowed = 'move';
                card.classList.add('dragging');
            });
            card.addEventListener('dragover', event => {
                if (dragged === null) return;
                event.preventDefault();
                event.dataTransfer.dropEffect = 'move';
                if (dragged !== position) card.classList.add('drop-target');
            });
            card.addEventListener('dragleave', event => {
                if (!card.contains(event.relatedTarget)) card.classList.remove('drop-target');
            });
            card.addEventListener('drop', event => {
                if (dragged === null) return;
                event.preventDefault();
                move(dragged, position);
                dragged = null;
                card.classList.remove('drop-target');
            });
            card.addEventListener('dragend', () => {
                dragged = null;
                for (const item of grid.children) item.classList.remove('dragging', 'drop-target');
            });
            grid.append(card);
        });
    }

    async function preview(getFile) {
        if (busy) return;
        setBusy(true);
        error.textContent = '';
        status.textContent = 'Preparing page previews…';
        try {
            const next = await getFile();
            if (!next || !next.name.toLowerCase().endsWith('.pdf')) throw new Error('Choose a PDF file.');
            const data = new FormData();
            data.append('file', next);
            const response = await checked(await fetch(root.dataset.previewUrl, {method: 'POST', body: data}));
            const result = await response.json();
            pages = result.pages.map((preview, index) => ({preview, index}));
            file = next;
            get('organizer-file-name').textContent = file.name;
            render();
            get('work-area').hidden = false;
            status.textContent = `${pages.length} pages ready to organize.`;
        } catch (err) {
            status.textContent = '';
            error.textContent = err.message;
        } finally {
            input.value = '';
            setBusy(false);
        }
    }

    choose.addEventListener('click', () => input.click());
    input.addEventListener('change', () => {
        if (input.files.length) void preview(() => input.files[0]);
    });
    sample.addEventListener('click', () => preview(async () => {
        const response = await checked(await fetch(root.dataset.sampleUrl));
        return new File([await response.blob()], 'EasyPDF-sample.pdf', {type: 'application/pdf'});
    }));
    dropZone.addEventListener('dragover', event => {
        event.preventDefault();
        if (!busy) dropZone.classList.add('dragover');
    });
    dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));
    dropZone.addEventListener('drop', event => {
        event.preventDefault();
        dropZone.classList.remove('dragover');
        const next = event.dataTransfer.files[0];
        if (next) void preview(() => next);
    });
    save.addEventListener('click', async () => {
        if (!file || busy) return;
        setBusy(true);
        error.textContent = '';
        status.textContent = 'Exporting PDF…';
        try {
            const data = new FormData();
            data.append('file', file);
            for (const page of pages) data.append('order', page.index);
            const response = await checked(await fetch(root.dataset.exportUrl, {method: 'POST', body: data}));
            const url = URL.createObjectURL(await response.blob());
            const link = document.createElement('a');
            link.href = url;
            link.download = 'EasyPDF-organized.pdf';
            link.click();
            setTimeout(() => URL.revokeObjectURL(url), 1000);
            status.textContent = 'Download started.';
        } catch (err) {
            status.textContent = '';
            error.textContent = err.message;
        } finally {
            setBusy(false);
        }
    });
})();
