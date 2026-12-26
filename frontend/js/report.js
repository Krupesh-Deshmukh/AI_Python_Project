/**
 * Hydrates the integrated 26-section Academic Project Report with:
 *   1. Editable metadata from `project-config.js`
 *   2. Real ML evaluation metrics from `/api/v1/model-info` (never fabricated!)
 *   3. Print / Save as PDF trigger
 */
(function () {
  function hydrateProjectMetadata() {
    const cfg = window.PROJECT_CONFIG;
    if (!cfg) return;

    document.querySelectorAll("[data-cfg]").forEach((el) => {
      const key = el.dataset.cfg;
      if (cfg[key]) el.textContent = cfg[key];
    });

    const teamBody = document.getElementById("report-team-rows");
    if (teamBody && Array.isArray(cfg.teamMembers)) {
      teamBody.innerHTML = cfg.teamMembers
        .map(
          (m, idx) => `
          <tr>
            <td>${idx + 1}</td>
            <td><strong>${window.UI.escapeHtml(m.name)}</strong></td>
            <td class="font-mono">${window.UI.escapeHtml(m.roll)}</td>
            <td>${window.UI.escapeHtml(m.role)}</td>
          </tr>`
        )
        .join("");
    }
  }

  function hydrateModelMetrics(info) {
    if (!info || !info.total_samples) return;
    const set = (id, text) => {
      const el = document.getElementById(id);
      if (el) el.textContent = text;
    };

    const pct = (v) => `${(Number(v) * 100).toFixed(1)}%`;
    set("rep-dataset-size", String(info.total_samples));
    set("rep-num-classes", String(info.num_classes));
    set("rep-vocab-size", String(info.vocabulary_size));
    set("rep-holdout-acc", pct(info.holdout_accuracy));
    set("rep-holdout-f1", pct(info.holdout_f1_weighted));
    set("rep-top3-acc", pct(info.holdout_top3_accuracy));
    set("rep-cv-f1", `${pct(info.cv_f1_mean)} ± ${(Number(info.cv_f1_std) * 100).toFixed(1)}%`);
    set("rep-train-date", info.trained_at ? info.trained_at.slice(0, 10) : "—");
    set("rep-eval-note", info.evaluation_note || "");

    const perClassBody = document.getElementById("report-per-class-rows");
    if (perClassBody && Array.isArray(info.per_class_metrics)) {
      perClassBody.innerHTML = info.per_class_metrics
        .map(
          (row) => `
          <tr>
            <td>${window.UI.escapeHtml(row.role)}</td>
            <td class="font-mono">${(row.precision * 100).toFixed(1)}%</td>
            <td class="font-mono">${(row.recall * 100).toFixed(1)}%</td>
            <td class="font-mono">${(row.f1_score * 100).toFixed(1)}%</td>
            <td class="font-mono">${row.support}</td>
          </tr>`
        )
        .join("");
    }
  }

  function initPrintButton() {
    document.querySelectorAll("[data-action='print-report']").forEach((btn) => {
      btn.addEventListener("click", () => {
        window.UI.switchView("report");
        setTimeout(() => window.print(), 220);
      });
    });
  }

  window.Report = {
    hydrateProjectMetadata,
    hydrateModelMetrics,
    initPrintButton
  };
})();
