document.addEventListener('DOMContentLoaded', () => {
    initDragDrop();
    initInlineEdit();
});

function initDragDrop() {
    document.addEventListener('dragstart', (e) => {
        const goal = e.target.closest?.('.goal');
        if (goal && !goal.classList.contains('goal--done') && goal.getAttribute('draggable') === 'true') {
            goal.classList.add('is-dragging');
            e.dataTransfer.effectAllowed = 'move';
            e.dataTransfer.setData('text/plain', JSON.stringify({
                type: goal.dataset.type,
                day: goal.dataset.day,
                context: goal.dataset.context
            }));
        }
    });

    document.addEventListener('dragend', (e) => {
        const goal = e.target.closest?.('.goal');
        if (goal) goal.classList.remove('is-dragging');
    });

    document.addEventListener('dragover', (e) => {
        const zone = e.target.closest?.('.drop-zone');
        if (zone) {
            e.preventDefault();
            zone.classList.add('is-target');
        }
    });

    document.addEventListener('dragleave', (e) => {
        const zone = e.target.closest?.('.drop-zone');
        if (zone && !zone.contains(e.relatedTarget)) {
            zone.classList.remove('is-target');
        }
    });

    document.addEventListener('drop', (e) => {
        const zone = e.target.closest?.('.drop-zone');
        if (zone) {
            e.preventDefault();
            zone.classList.remove('is-target');
            const data = JSON.parse(e.dataTransfer.getData('text/plain'));
            completeGoal(data.type, data.day, data.context);
        }
    });
}

function completeGoal(type, day, ctx) {
    const url = type === 'week' ? `/week/complete?context=${ctx}` : `/day/${day}/complete?context=${ctx}`;
    const target = type === 'week' ? '#week-section' : `#day-${day}`;

    fetch(url, { method: 'POST' })
        .then(r => r.text())
        .then(html => {
            document.querySelector(target).innerHTML = html;
            if (type === 'week') {
                return fetch(`/?context=${ctx}`);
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
    document.querySelectorAll('.goal__text[contenteditable="true"]').forEach(el => {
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
    const goal = el.closest('.goal');
    const type = goal.dataset.type;
    const day = goal.dataset.day;
    const ctx = goal.dataset.context;

    const url = type === 'week' ? `/week/goal?context=${ctx}` : `/day/${day}/goal?context=${ctx}`;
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

function makeAddButton(type, day, ctx) {
    const btn = document.createElement('button');
    btn.type = 'button';
    if (type === 'week') {
        btn.className = 'week__add';
        btn.setAttribute('onclick', `addWeekGoal(this, '${ctx}')`);
        btn.textContent = "add the week's goal";
    } else {
        btn.className = 'add-goal';
        btn.setAttribute('onclick', `addDayGoal(this, '${day}', '${ctx}')`);
        btn.textContent = 'add';
    }
    return btn;
}

function spawnEditable(type, day, ctx) {
    const goal = document.createElement('div');
    goal.className = type === 'week' ? 'goal goal--week' : 'goal';
    goal.innerHTML = '<span class="goal__text" contenteditable="true"></span>';
    return goal;
}

function wireNewGoal(goal, type, day, ctx) {
    const textEl = goal.querySelector('.goal__text');
    textEl.focus();

    const saveUrl = type === 'week' ? `/week/goal?context=${ctx}` : `/day/${day}/goal?context=${ctx}`;
    const target = type === 'week' ? '#week-section' : `#day-${day}`;

    const cancel = () => goal.replaceWith(makeAddButton(type, day, ctx));

    const onBlur = () => {
        textEl.removeEventListener('blur', onBlur);
        const text = textEl.textContent.trim();
        if (!text) return cancel();
        const formData = new FormData();
        formData.append('text', text);
        fetch(saveUrl, { method: 'POST', body: formData })
            .then(r => r.text())
            .then(html => {
                document.querySelector(target).innerHTML = html;
                initInlineEdit();
            });
    };

    textEl.addEventListener('blur', onBlur);
    textEl.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') { e.preventDefault(); textEl.blur(); }
        else if (e.key === 'Escape') { textEl.removeEventListener('blur', onBlur); cancel(); }
    });
}

function addWeekGoal(el, ctx) {
    const goal = spawnEditable('week', null, ctx);
    el.replaceWith(goal);
    wireNewGoal(goal, 'week', null, ctx);
}

function addDayGoal(el, day, ctx) {
    const goal = spawnEditable('day', day, ctx);
    el.replaceWith(goal);
    wireNewGoal(goal, 'day', day, ctx);
}
