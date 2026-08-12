(() => {
  "use strict";

  let sourcePath = null;
  let isFolder = false;
  let outputRoot = null;

  const els = {};

  function cacheEls() {
    [
      "pick-file",
      "pick-folder",
      "pick-output",
      "source-path",
      "output-path",
      "out-ai",
      "out-human",
      "ai-options",
      "human-options",
      "convert",
      "progress-section",
      "progress-list",
      "summary",
      "open-output",
    ].forEach((id) => {
      els[id] = document.getElementById(id);
    });
  }

  function updateConvertEnabled() {
    const hasOutputType = els["out-ai"].checked || els["out-human"].checked;
    els["convert"].disabled = !sourcePath || !hasOutputType;
  }

  async function pickFile() {
    const path = await window.pywebview.api.pick_file();
    if (!path) return;
    sourcePath = path;
    isFolder = false;
    els["source-path"].textContent = path;
    els["source-path"].classList.remove("path-display--empty");
    updateConvertEnabled();
  }

  async function pickFolder() {
    const path = await window.pywebview.api.pick_folder();
    if (!path) return;
    sourcePath = path;
    isFolder = true;
    els["source-path"].textContent = path;
    els["source-path"].classList.remove("path-display--empty");
    updateConvertEnabled();
  }

  async function pickOutputFolder() {
    const path = await window.pywebview.api.pick_output_folder();
    if (!path) return;
    outputRoot = path;
    els["output-path"].innerHTML = "";
    els["output-path"].textContent = path;
  }

  function toggleSubOptions(checkbox, subOptions) {
    subOptions.hidden = !checkbox.checked;
    updateConvertEnabled();
  }

  function selectedImageMode(name) {
    const el = document.querySelector(`input[name="${name}"]:checked`);
    return el ? el.value : null;
  }

  function resetProgressUI() {
    els["progress-section"].hidden = false;
    els["progress-list"].innerHTML = "";
    els["summary"].hidden = true;
    els["open-output"].hidden = true;
  }

  function addProgressItem(file, status, error) {
    const li = document.createElement("li");
    li.className = `progress-item ${status}`;
    // Split on both separators so basenames come out right on Windows (\) too.
    const name = file.split(/[/\\]/).pop();

    // Build via textContent, never innerHTML: the filename comes from disk and
    // could contain HTML (e.g. a PDF named `x<img onerror=...>.pdf`), which
    // would otherwise execute JS with access to window.pywebview.api.
    const statusEl = document.createElement("span");
    statusEl.className = "status";
    statusEl.textContent = status === "ok" ? "✓" : "✕";
    const nameEl = document.createElement("span");
    nameEl.className = "name";
    nameEl.textContent = name;
    li.appendChild(statusEl);
    li.appendChild(nameEl);

    if (error) {
      const errEl = document.createElement("div");
      errEl.className = "error-msg";
      errEl.textContent = error;
      li.appendChild(errEl);
    }
    els["progress-list"].appendChild(li);
  }

  async function convert() {
    const settings = {
      output_types: [
        ...(els["out-ai"].checked ? ["ai"] : []),
        ...(els["out-human"].checked ? ["human"] : []),
      ],
      ai_image_mode: selectedImageMode("ai-image-mode"),
      human_image_mode: selectedImageMode("human-image-mode"),
      output_root: outputRoot,
    };

    resetProgressUI();
    els["convert"].disabled = true;
    els["convert"].textContent = "Convertendo…";

    await window.pywebview.api.start_conversion(sourcePath, outputRoot, settings);
  }

  window.onProgress = function (file, status, error) {
    addProgressItem(file, status, error);
  };

  window.onComplete = function (done, errors, outRoot) {
    els["convert"].disabled = false;
    els["convert"].textContent = "Converter";
    updateConvertEnabled();

    els["summary"].hidden = false;
    els["summary"].textContent =
      errors > 0
        ? `${done} arquivo(s) convertido(s), ${errors} com erro.`
        : `${done} arquivo(s) convertido(s) com sucesso.`;

    // Only offer to open the output folder if something was actually written -
    // with 0 conversions the MD folder may not exist yet.
    if (done > 0) {
      els["open-output"].hidden = false;
      els["open-output"].onclick = () => window.pywebview.api.open_output_folder(outRoot);
    }
  };

  async function restorePrefs() {
    const prefs = await window.pywebview.api.load_prefs();
    if (!prefs) return;

    els["out-ai"].checked = prefs.output_types.includes("ai");
    els["out-human"].checked = prefs.output_types.includes("human");

    if (prefs.output_root) {
      outputRoot = prefs.output_root;
      els["output-path"].textContent = prefs.output_root;
    }

    if (prefs.ai_image_mode) {
      const el = document.querySelector(
        `input[name="ai-image-mode"][value="${prefs.ai_image_mode}"]`
      );
      if (el) el.checked = true;
    }
    if (prefs.human_image_mode) {
      const el = document.querySelector(
        `input[name="human-image-mode"][value="${prefs.human_image_mode}"]`
      );
      if (el) el.checked = true;
    }

    toggleSubOptions(els["out-ai"], els["ai-options"]);
    toggleSubOptions(els["out-human"], els["human-options"]);
  }

  function init() {
    cacheEls();

    els["pick-file"].addEventListener("click", pickFile);
    els["pick-folder"].addEventListener("click", pickFolder);
    els["pick-output"].addEventListener("click", pickOutputFolder);
    els["convert"].addEventListener("click", convert);

    els["out-ai"].addEventListener("change", () =>
      toggleSubOptions(els["out-ai"], els["ai-options"])
    );
    els["out-human"].addEventListener("change", () =>
      toggleSubOptions(els["out-human"], els["human-options"])
    );

    updateConvertEnabled();
    restorePrefs();
  }

  window.addEventListener("pywebviewready", init);
})();
