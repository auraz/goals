// Edit interaction for prose bulletin. Clicking an editable region swaps it
// for a textarea; blur or Cmd+Enter saves via PUT; Esc cancels. Toolbar
// buttons (and Cmd+I / Cmd+D) toggle italic / strike tokens around the
// current selection.

(function () {
  function openEditor(region) {
    if (region.classList.contains("editing")) return;
    region.classList.add("editing");

    const raw = region.dataset.raw || "";
    const hxUrl = region.getAttribute("hx-put");
    const outerTag = region.tagName.toLowerCase();
    const outerClass = region.className.replace(" editing", "");
    const isWeekline = region.classList.contains("weekline");

    const form = document.createElement("form");
    form.className = "editor-form";

    const toolbar = document.createElement("div");
    toolbar.className = "editor-toolbar";
    const btnItalic = makeToolbarButton("italic", () => wrapSelection(textarea, "*", "*"));
    const btnDone = makeToolbarButton("done", () => wrapSelection(textarea, "~~", "~~"));
    toolbar.appendChild(btnItalic);
    toolbar.appendChild(btnDone);

    const textarea = document.createElement("textarea");
    textarea.className = "editor" + (isWeekline ? " editor--weekline" : "");
    textarea.value = raw;
    textarea.setAttribute("autocorrect", "off");
    textarea.setAttribute("spellcheck", "true");
    autosizeTextarea(textarea);
    textarea.addEventListener("input", () => autosizeTextarea(textarea));

    textarea.addEventListener("keydown", (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
        e.preventDefault();
        save();
      } else if ((e.metaKey || e.ctrlKey) && (e.key === "i" || e.key === "I")) {
        e.preventDefault();
        wrapSelection(textarea, "*", "*");
      } else if ((e.metaKey || e.ctrlKey) && (e.key === "d" || e.key === "D")) {
        e.preventDefault();
        wrapSelection(textarea, "~~", "~~");
      } else if (e.key === "Escape") {
        e.preventDefault();
        cancel();
      }
    });

    textarea.addEventListener("blur", (e) => {
      // Delay save so clicks on toolbar buttons don't trigger blur-save mid-click.
      setTimeout(() => {
        if (!form.contains(document.activeElement)) save();
      }, 100);
    });

    form.appendChild(toolbar);
    form.appendChild(textarea);

    region.replaceWith(form);
    textarea.focus();
    textarea.setSelectionRange(raw.length, raw.length);

    function save() {
      const formData = new URLSearchParams();
      formData.append("text", textarea.value);
      fetch(hxUrl, {
        method: "PUT",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: formData.toString(),
        credentials: "same-origin",
      })
        .then((r) => r.text())
        .then((html) => {
          const tpl = document.createElement("template");
          tpl.innerHTML = html.trim();
          const fresh = tpl.content.firstElementChild;
          form.replaceWith(fresh);
          attachHandlers(fresh);
        })
        .catch(() => {
          // Network error — leave textarea in place for retry.
        });
    }

    function cancel() {
      const fresh = document.createElement(outerTag);
      fresh.className = outerClass.replace(" editing", "");
      for (const [k, v] of Object.entries(region.dataset)) {
        if (k !== "wired") fresh.dataset[k] = v;
      }
      fresh.innerHTML = region.innerHTML;
      form.replaceWith(fresh);
      attachHandlers(fresh);
    }
  }

  function makeToolbarButton(label, handler) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = label;
    btn.addEventListener("mousedown", (e) => e.preventDefault()); // keep textarea focused
    btn.addEventListener("click", handler);
    return btn;
  }

  function wrapSelection(textarea, left, right) {
    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    const before = textarea.value.slice(0, start);
    const selected = textarea.value.slice(start, end);
    const after = textarea.value.slice(end);
    const isWrapped = selected.startsWith(left) && selected.endsWith(right);
    let replacement;
    if (isWrapped) {
      replacement = selected.slice(left.length, selected.length - right.length);
    } else {
      replacement = left + selected + right;
    }
    textarea.value = before + replacement + after;
    const newStart = start;
    const newEnd = start + replacement.length;
    textarea.focus();
    textarea.setSelectionRange(newStart, newEnd);
    autosizeTextarea(textarea);
  }

  function autosizeTextarea(textarea) {
    textarea.style.height = "auto";
    textarea.style.height = textarea.scrollHeight + "px";
  }

  function attachHandlers(root) {
    const regions = root.matches
      ? (root.matches("[data-region]") ? [root] : root.querySelectorAll("[data-region]"))
      : root.querySelectorAll("[data-region]");
    regions.forEach((region) => {
      if (region.classList.contains("day--archived") || region.classList.contains("weekline--archived")) return;
      if (region.dataset.wired === "1") return;
      region.dataset.wired = "1";
      region.addEventListener("click", () => openEditor(region));
    });
  }

  document.addEventListener("DOMContentLoaded", () => attachHandlers(document));
})();
