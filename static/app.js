document.addEventListener('DOMContentLoaded', () => {
    initDragDrop();
    initInlineEdit();
});

function initDragDrop() {
    document.addEventListener('dragstart', (e) => {
        if (e.target.classList.contains('goal-card') && !e.target.classList.contains('done')) {
            e.target.classList.add('dragging');
            e.dataTransfer.effectAllowed = 'move';
            e.dataTransfer.setData('text/plain', JSON.stringify({
                type: e.target.dataset.type,
                day: e.target.dataset.day,
                token: e.target.dataset.token,
                context: e.target.dataset.context
            }));
        }
    });

    document.addEventListener('dragend', (e) => {
        if (e.target.classList.contains('goal-card')) {
            e.target.classList.remove('dragging');
        }
    });

    document.addEventListener('dragover', (e) => {
        if (e.target.classList.contains('drop-zone')) {
            e.preventDefault();
            e.target.classList.add('drag-over');
        }
    });

    document.addEventListener('dragleave', (e) => {
        if (e.target.classList.contains('drop-zone')) {
            e.target.classList.remove('drag-over');
        }
    });

    document.addEventListener('drop', (e) => {
        if (e.target.classList.contains('drop-zone')) {
            e.preventDefault();
            e.target.classList.remove('drag-over');
            const data = JSON.parse(e.dataTransfer.getData('text/plain'));
            completeGoal(data.type, data.day, data.token, data.context);
        }
    });
}

function completeGoal(type, day, token, ctx) {
    const url = type === 'week' ? `/week/complete?token=${token}&context=${ctx}` : `/day/${day}/complete?token=${token}&context=${ctx}`;
    const target = type === 'week' ? '#week-section' : `#day-${day}`;

    fetch(url, { method: 'POST' })
        .then(r => r.text())
        .then(html => {
            document.querySelector(target).innerHTML = html;
            if (type === 'week') {
                return fetch(`/?token=${token}&context=${ctx}`);
            }
        })
        .then(r => r && r.text())
        .then(html => {
            if (html) {
                const parser = new DOMParser();
                const doc = parser.parseFromString(html, 'text/html');
                const newWeekDone = doc.querySelector('#week-done-zone');
                if (newWeekDone) {
                    document.querySelector('#week-done-zone').innerHTML = newWeekDone.innerHTML;
                }
            }
            initInlineEdit();
        });
}

function initInlineEdit() {
    document.querySelectorAll('.goal-card-text[contenteditable="true"]').forEach(el => {
        el.removeEventListener('blur', handleBlur);
        el.removeEventListener('keydown', handleKeydown);
        el.addEventListener('blur', handleBlur);
        el.addEventListener('keydown', handleKeydown);
    });
}

function handleBlur(e) {
    const el = e.target;
    const newText = el.textContent.trim();
    const originalText = el.dataset.original;
    if (newText && newText !== originalText) {
        saveGoalEdit(el, newText);
    } else if (!newText) {
        el.textContent = originalText;
    }
}

function handleKeydown(e) {
    if (e.key === 'Enter') {
        e.preventDefault();
        e.target.blur();
    } else if (e.key === 'Escape') {
        e.target.textContent = e.target.dataset.original;
        e.target.blur();
    }
}

function saveGoalEdit(el, newText) {
    const card = el.closest('.goal-card');
    const type = card.dataset.type;
    const day = card.dataset.day;
    const token = card.dataset.token;
    const ctx = card.dataset.context;

    const url = type === 'week' ? `/week/goal?token=${token}&context=${ctx}` : `/day/${day}/goal?token=${token}&context=${ctx}`;
    const target = type === 'week' ? '#week-section' : `#day-${day}`;

    const formData = new FormData();
    formData.append('text', newText);

    fetch(url, { method: 'PUT', body: formData })
        .then(r => r.text())
        .then(html => {
            document.querySelector(target).innerHTML = html;
            initInlineEdit();
        });
}

function addWeekGoal(el, token, ctx) {
    const card = document.createElement('div');
    card.className = 'goal-card';
    card.innerHTML = '<span class="goal-card-text" contenteditable="true"></span>';
    el.replaceWith(card);

    const textEl = card.querySelector('.goal-card-text');
    textEl.focus();

    textEl.addEventListener('blur', function onBlur() {
        const text = textEl.textContent.trim();
        if (text) {
            const formData = new FormData();
            formData.append('text', text);
            fetch(`/week/goal?token=${token}&context=${ctx}`, { method: 'POST', body: formData })
                .then(r => r.text())
                .then(html => {
                    document.querySelector('#week-section').innerHTML = html;
                    initInlineEdit();
                });
        } else {
            card.outerHTML = `<div class="add-goal" onclick="addWeekGoal(this, '${token}', '${ctx}')">+</div>`;
        }
        textEl.removeEventListener('blur', onBlur);
    });

    textEl.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            textEl.blur();
        } else if (e.key === 'Escape') {
            card.outerHTML = `<div class="add-goal" onclick="addWeekGoal(this, '${token}', '${ctx}')">+</div>`;
        }
    });
}

function addDayGoal(el, day, token, ctx) {
    const card = document.createElement('div');
    card.className = 'goal-card';
    card.innerHTML = '<span class="goal-card-text" contenteditable="true"></span>';
    el.replaceWith(card);

    const textEl = card.querySelector('.goal-card-text');
    textEl.focus();

    textEl.addEventListener('blur', function onBlur() {
        const text = textEl.textContent.trim();
        if (text) {
            const formData = new FormData();
            formData.append('text', text);
            fetch(`/day/${day}/goal?token=${token}&context=${ctx}`, { method: 'POST', body: formData })
                .then(r => r.text())
                .then(html => {
                    document.querySelector(`#day-${day}`).innerHTML = html;
                    initInlineEdit();
                });
        } else {
            card.outerHTML = `<div class="add-goal" onclick="addDayGoal(this, '${day}', '${token}', '${ctx}')">+</div>`;
        }
        textEl.removeEventListener('blur', onBlur);
    });

    textEl.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            textEl.blur();
        } else if (e.key === 'Escape') {
            card.outerHTML = `<div class="add-goal" onclick="addDayGoal(this, '${day}', '${token}', '${ctx}')">+</div>`;
        }
    });
}
